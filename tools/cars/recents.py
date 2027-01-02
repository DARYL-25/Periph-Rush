# v91 : camionnettes récentes (références de marché : Renault Trafic 2021+ et Renault Master 2024+). Gabarits réels, dessin du jeu, aucun logo.
import numpy as np, modeles as M
from carkit import *
from body import *
NO, GF, CH = (.018, .018, .02), (.030, .031, .034), (.34, .35, .36)
NB = lambda P, e: (lambda Q: np.max([e - np.linalg.norm((Q - a) - np.clip(((Q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1) for a, b in zip(np.array(P[:-1], float), np.array(P[1:], float))], 0))

def av_trafic(m, S):
    """calandre large à joncs chromés reliée aux phares, signature en C, bouclier gris en deux étages avec boomerangs chromés"""
    import cars as c
    F = [(.535, .628), (.525, .742), (.78, .782), (1.10, .838), (1.13, .800), (1.02, .700), (.90, .640), (.70, .618)]; zone(m, 'front', F, 4, r=.008)
    zone(m, 'front', NB([(.56, .728), (.80, .764), (1.085, .815)], .0085), 5, only=(4,)); zone(m, 'front', NB([(.72, .636), (.86, .650), (.935, .735)], .0085), 5, only=(4,))
    c.modules(m, (.575, .685), .656, .046, .082)
    for k in range(3): zone(m, 'front', NB([(.925 + k * .018, .715 + k * .026), (1.02 + k * .018, .735 + k * .026)], .0042), 15, only=(4,))
    G = [(-1, .505), (.44, .512), (.535, .600), (.520, .738), (-1, .728)]; zone(m, 'front', G, 7, r=.014)
    zone(m, 'front', lambda Q: np.minimum(sd_poly(Q, G, .014), .009 - np.abs(Q[:, 1] - .714 - Q[:, 0] * .02)), 15, only=(7,))
    for y in (.560, .612, .664): zone(m, 'front', lambda Q: np.minimum(sd_poly(Q, G, .014) - .006, .0125 - np.abs(Q[:, 1] - y)), 14, only=(7,)); zone(m, 'front', lambda Q: np.minimum(sd_poly(Q, G, .014) - .010, .0034 - np.abs(Q[:, 1] - y - .009)), 15, only=(14,))
    zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(sd_poly(Q, G, .014) + .008), np.minimum(.60 - Q[:, 1], Q[:, 1] - .40)), 15)
    c.bouclier(m, .462); zone(m, 'front', lambda Q: np.minimum(.455 - Q[:, 1], np.minimum(Q[:, 1] - .405, .60 - Q[:, 0])), 10, only=(2,))
    zone(m, 'front', [(-1, .275), (.60, .275), (.66, .385), (-1, .385)], 7, only=(2,), r=.012)
    for y in (.300, .330, .360): zone(m, 'front', lambda Q: seg(Q, y, .0075, -1, .8), 14, only=(7,))
    zone(m, 'front', [(.74, .300), (.98, .320), (1.00, .420), (.80, .410)], 7, only=(2,), r=.012); zone(m, 'front', lambda Q: .024 - np.hypot(Q[:, 0] - .89, Q[:, 1] - .368), 5, only=(7,)); zone(m, 'front', NB([(.70, .395), (.745, .312), (.86, .288)], .0115), 15, only=(2, 7))

def av_master(m, S):
    """face haute et droite : deux bandes noires à nervures verticales séparées par un jonc, phares fins, grande lame lumineuse qui descend vers le bouclier noir"""
    import cars as c
    N = [(-1, .742), (.58, .742), (.60, .842), (-1, .838)]; B = [(-1, .535), (.40, .535), (.535, .610), (.560, .722), (-1, .722)]
    zone(m, 'front', N, 7, r=.006); zone(m, 'front', B, 7, r=.014)
    for i in range(21): zone(m, 'front', lambda Q, x=.014 + i * .0285: np.minimum(.0070 - np.abs(Q[:, 0] - x), np.maximum(sd_poly(Q, N, .006), sd_poly(Q, B, .014)) - .007), 14, only=(7,))
    zone(m, 'front', lambda Q: seg(Q, .732, .0085, -1, .70), 15, only=(0, 7))
    P = [(.60, .745), (.60, .842), (.98, .872), (1.13, .880), (1.15, .760), (1.06, .610), (.84, .505), (.79, .520), (.95, .640), (.985, .735), (.90, .742)]; zone(m, 'front', P, 4, r=.006)
    zone(m, 'front', NB([(.72, .748), (1.030, .752), (1.005, .640), (.845, .530)], .0115), 5, only=(4,)); zone(m, 'front', NB([(1.045, .752), (1.060, .850)], .0095), 5, only=(4,))
    c.modules(m, (.635, .735, .835), .775, .050, .078)
    zone(m, 'front', [(-1, .10), (1.35, .10), (1.35, .560), (1.06, .590), (.82, .500), (.58, .470), (-1, .465)], 2, r=.012, only=(0,))
    zone(m, 'front', [(-1, .405), (.60, .405), (.66, .445), (-1, .445)], 7, only=(2,), r=.006); zone(m, 'front', [(-1, .262), (.62, .262), (.70, .350), (-1, .350)], 7, only=(2,), r=.010)
    for i in range(22): zone(m, 'front', lambda Q, x=.015 + i * .032: np.minimum(.0075 - np.abs(Q[:, 0] - x), np.minimum(Q[:, 1] - .268, .344 - Q[:, 1])), 14, only=(7,))
    zone(m, 'front', [(.78, .285), (1.00, .300), (1.03, .455), (.84, .440)], 7, only=(2,), r=.012); zone(m, 'front', lambda Q: .026 - np.hypot(Q[:, 0] - .885, Q[:, 1] - .325), 5, only=(7,))

def seg(Q, y, h, a, b): return np.minimum(h - np.abs(Q[:, 1] - y), np.minimum(Q[:, 0] - a, b - Q[:, 0]))
def bas_trafic(m, S):   # protection grise en bas de caisse, qui remonte vers l'aile avant ; angles arrière gris
    a0, a1 = S['ax']; x0 = a0 - S['wr'] - .03; zone(m, 'sideA', [(a1, .1), (x0 + .2, .1), (x0 + .2, .415), (x0 - .32, .505), (a1 + .2, .545), (a1, .545)], 2, r=.01, only=(0,), mask=lambda m: m.N[:, 2] - .35)
def bas_master(m, S):   # bandeau noir à mi-hauteur, coupé en biais derrière la roue avant
    a0, a1 = S['ax']; x0 = a0 - S['wr'] - .12; zone(m, 'sideA', [(S['xr'] - .2, .545), (x0, .545), (x0 - .20, .700), (S['xr'] - .2, .700)], 2, r=.008, only=(0,), mask=lambda m: np.minimum(m.N[:, 2] - .30, np.abs(m.P[:, 0] - a1) - .30 - .0))
def arriere(C, S, m):
    """poignée encastrée, bouclier arrière à fleur, charnières fines, troisième feu"""
    import cars as c
    yb = float(S['Yf'](.88)) + .012; R = float(S['roofy'](S['xr'] + .3)); A = (.80, .27, .015); hw = S['hw']
    C.add('det', c.outw(c.rbox((float(S['fx'](yb)) - .006, yb - .02, .12), (.030, .050, .20), .012, 2)), c.K, w=99.); C.add('det', c.outw(c.rbox((float(S['fx'](.70)) - .006, .715, 0), (.030, .034, .66), .010, 2)), c.K, lod=2)
    for y in (.80, R - .42): C.add('det', c.outw(c.rbox((float(S['fx'](y)) + .060, y, float(S['fz'](y)) - .026), (.060, .075, .030), .010, 2)), c.K, mirror=True, lod=2)
    bow = lambda P: np.stack([P[:, 0] + .075 * (np.abs(P[:, 2]) / (hw - .03)) ** 6, P[:, 1], P[:, 2]], 1)
    C.add('det', c.outw(c.rbox((S['xr'] + .005, .455, 0), (.11, .21, 2 * hw - .05), .035, 3, None, bow)), c.K2, lod=3); C.add('det', c.outw(c.rbox((S['xr'] - .030, .563, 0), (.06, .006, 1.1), .002, 1)), (.060, .062, .066), lod=2)
    for s in (.70, -.70): C.add('lensR', c.outw(c.rbox((S['xr'] - .050, .400, s), (.012, .030, .15), .004, 1)), lod=2)
    a1 = S['a0'] - S['wb']
    for q in (a1 + .75, a1 + S['wb'] / 2 + .25): p, n = c.surf(m, q, .80); C.add('det', c.outw(c.rbox((q, .80, p[2] + .003), (.085, .028, .012), .005, 1)), A, mirror=True, lod=2)
    C.add('lensR', c.outw(c.rbox((S['xr'] + .015, R - .050, 0), (.03, .022, .42), .007, 1)), lod=2)
def _rec(c, b, *a, **k): return dict(M._util(c, b, *a, **k), marquage=arriere)
def v6(c):
    b = dict(M.comete(c), nose=.55, hood=.012, av=av_trafic, jante=dict(n=5, w=.060, twin=0, evase=-.10, courbe=.10, plein=1), rim=.222)
    return dict(_rec(c, b, 5.08, .978, 3.098, .02, plR=.66, feux=(.74, 1.17)), livree=bas_trafic, plF=.60, angle=(.50, 1.80), ybas=.50)
def v12(c):
    b = dict(M.fourgon(c), nose=.42, hood=.030, av=av_master, jante=dict(n=7, w=.046, twin=0, evase=.10, plein=1), rim=.222)
    return dict(_rec(c, b, 5.685, 1.04, 3.585, .18, plR=.66, feux=(.78, 1.33)), livree=bas_master, plF=.66, bas=.255, ybas=.30)
MODELS = dict(v6=v6, v12=v12)

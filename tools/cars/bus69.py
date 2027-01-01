# v88 — autobus de l'agglomération lyonnaise : rouge, noir et blanc. Dessins d'après deux photos, sans logo : lettrage simple.
#   python3 bus69.py <dossier> [123]
import sys; from gros import *; import gros as G
RG = (.62, .028, .030); NR = (.020, .021, .024); AM = (.75, .20, .01); BL = (.80, .81, .82)
def tcl(S, v=0):
    S.update(hw=1.275, wr=.48, ax=(3.30, -2.60), xm=5.55, xn=-5.65, pf=(4.8, 3.8), pr=(6, 6), toit_y=2.93, crown=.05, garde=.085,
             niv=[(.30, .10, 5.86, -5.92, 2), (.36, .02, 5.97, -5.99, 1), (.90, 0, 6.0, -6.0, 1), (1.6, 0, 5.985, -6.0, 1), (2.30, .015, 5.90, -5.985, 1), (2.62, .035, 5.82, -5.965, 1), (2.80, .085, 5.74, -5.93, 2), (2.90, .22, 5.60, -5.82, 1)])
    m = surface(S, 300); C = Car(); col = {18: ('det', NR), 19: ('det', RG), 20: ('det', (.30, .31, .33)), 21: ('det', AM)}; yb, yr, yh = .84, 1.27, 2.66; xf = 1.72   # bas du rouge, bas des vitres, haut du noir ; pointe de la flèche
    # flancs : bandeau noir vitré, bande rouge en flèche, filet rouge de pavillon
    zone(m, 'sideA', R4(-5.86, 5.72, yr, yh), 18, r=.02, mask=side); zone(m, 'sideA', [(-5.95, yb), (xf, yb), (xf + .30, (yb + yr) / 2), (xf, yr + .005), (-5.95, yr + .005)], 19, mask=side)
    zone(m, 'sideA', [(xf + .03, yb), (5.72, yb - .10 if v else yb), (5.72, yr + .01), (xf + .03, yr + .01), (xf + .33, (yb + yr) / 2)], 18, only=(0,), mask=side); zone(m, 'sideA', R4(-4.6 if not v else -5.7, 5.62, 2.70, 2.775), 19, only=(0,), r=.01)
    B = [5.20, 4.02, 2.40, .98, -.44, -1.86, -3.28, -4.60]
    for a, b in zip(B[:-1], B[1:]):
        zone(m, 'sideA', R4(b + .03, a - .03, yr + .09, yh - .10), 1, only=(18,), r=.05, mask=side)
        if a < 4.1 and a > -3: zone(m, 'sideA', lambda Q: np.minimum(.010 - np.abs(Q[:, 1] - 2.20), np.minimum(Q[:, 0] - b - .03, a - .03 - Q[:, 0])), 18, only=(1,), mask=side)
    for i in range(13): zone(m, 'sideA', lambda Q, y=1.50 + i * .08: np.minimum(.022 - np.abs(Q[:, 1] - y), .32 - np.abs(Q[:, 0] + 5.30)), 7, only=(18,), mask=side)
    line([(-5.9, yb), (5.6, yb)], 'sideA', .007, m, 3, only=(0, 19, 18), mask=side)
    for x in (4.9, 1.75, .4, -1.2, -3.45, -4.5): line([(x, .44), (x, yr)], 'sideA', .006, m, 3, only=(0, 19), mask=side)
    for x in (1.1, -.3, -3.9, 4.4): zone(m, 'sideA', lambda Q: np.minimum(.055 - np.abs(Q[:, 0] - x), .022 - np.abs(Q[:, 1] - .66)), 21, only=(0,), mask=side)
    # face avant : grand masque noir, pare-brise, V rouge, bouclier blanc
    zone(m, 'zy', [(-1, .98), (1.18, 1.16), (1.16, 2.70), (.98, 2.84), (-1, 2.84)], 18, only=(0, 18, 19), r=.05, mask=fr); zone(m, 'zy', [(-1, 1.17), (1.13, 1.30), (1.11, 2.42), (-1, 2.42)], 1, only=(18,), r=.05, mask=fr)
    zone(m, 'zy', [(0, .70), (1.25, .90), (1.25, 1.17), (0, .90)], 19, only=(0, 18), mask=fr); zone(m, 'zy', [(-.1, .60), (.74, .60), (.62, .74), (-.1, .70)], 20, only=(0, 19), r=.02, mask=fr)
    for i in range(3): zone(m, 'zy', lambda Q, y=.625 + i * .036: np.minimum(.010 - np.abs(Q[:, 1] - y), .66 - Q[:, 0]), 7, only=(20,), mask=fr)
    zone(m, 'zy', [(.76, .58), (.80, .76), (1.16, .84), (1.20, .60)], 4, only=(0, 19), r=.04, mask=lambda m: m.N[:, 0] - .3); zone(m, 'zy', lambda Q: .060 - np.hypot(Q[:, 0] - .90, Q[:, 1] - .68), 15, only=(4,), mask=fr); zone(m, 'zy', lambda Q: .044 - np.hypot(Q[:, 0] - .90, Q[:, 1] - .68), 5, only=(15,), mask=fr)
    zone(m, 'zy', lambda Q: np.minimum(.011 - np.abs(Q[:, 1] - .775 - (Q[:, 0] - 1.0) * .2), np.minimum(Q[:, 0] - .82, 1.14 - Q[:, 0])), 5, only=(4,), mask=lambda m: m.N[:, 0] - .3)
    # face arrière : panneau noir entre montants blancs, bas rouge, feux verticaux
    zone(m, 'zy', [(-1, .64), (1.02, .64), (1.05, 1.0), (1.05, 2.70), (-1, 2.70)], 18, only=(0, 18, 19), r=.08, mask=re); zone(m, 'zy', [(-1, .78), (.94, .78), (1.0, 1.08), (-1, 1.08)], 19, only=(18,), r=.04, mask=re); zone(m, 'zy', R4(-1, .94, 2.18, 2.58), 1, only=(18,), r=.05, mask=re)
    zone(m, 'zy', R4(-1, .60, 1.10, 2.02), 7, only=(18, 19), r=.03, mask=re); zone(m, 'zy', R4(-1, .57, 1.13, 1.99), 18, only=(7,), r=.03, mask=re)
    for i in range(4): zone(m, 'zy', R4(.70, .92, 1.20 + i * .24, 1.38 + i * .24), 20, only=(18,), r=.03, mask=re)
    zone(m, 'zy', [(1.05, .74), (1.17, .78), (1.19, 1.62), (1.13, 1.66), (1.07, 1.10)], 6, only=(0, 18, 19), r=.03, mask=lambda m: -m.N[:, 0] - .15); zone(m, 'zy', R4(1.06, 1.20, 1.20, 1.34), 21, only=(6,), mask=lambda m: -m.N[:, 0] - .15); zone(m, 'zy', R4(1.06, 1.20, .92, 1.04), 15, only=(6,), mask=lambda m: -m.N[:, 0] - .15)
    zone(m, 'zy', R4(-1, .98, .36, .62), 10, only=(0,), r=.04, mask=re)
    recess(m, 1, .004, 10); recess(m, 7, .015, 7); recess(m, 4, .008, 10); finir(C, m, S, col, .72); Z = (0, 1, 2, 3, 7, 10, 14, 18, 19, 20, 21)
    # portes à droite, vantaux vitrés, disques de sens interdit sur les portes de sortie
    PX = ((4.62, 1), (.10, 0), (-4.20, 0)) if not v else ((4.62, 1), (-.20, 0))
    for x, av in PX:
        V.decal(C, S, m, 'cote', lambda u, w: sd_poly(np.stack([u, w], 1), R4(-.68, .68, -1.10, 1.10), .03), (x, 1.50, .68, 1.10), NR, 1., zones=Z, up=.006, cotes=(1,), lod=3)
        for d in (-.325, .325):
            V.decal(C, S, m, 'cote', lambda u, w: sd_poly(np.stack([u, w], 1), R4(-.27, .27, -1.0, 1.0), .05), (x + d, 1.52, .27, 1.0), 'glass', 1., zones=Z, up=.010, cotes=(1,), lod=3)
            if not av: V.decal(C, S, m, 'cote', lambda u, w: .085 - np.hypot(u, w), (x + d, 1.42, .085, .085), RG, .1, zones=Z, up=.014, cotes=(1,), lod=2); V.decal(C, S, m, 'cote', lambda u, w: np.minimum(.055 - np.abs(u), .013 - np.abs(w)), (x + d, 1.42, .055, .013), BL, .05, zones=Z, up=.018, cotes=(1,), lod=1)
    # lettrage simple et girouettes
    led = 'lensF'; n, d = (('38', 'E P A') if not v else ('90', 'GARE DE VAISE')); num = '3617' if not v else '7011'
    V.texte(C, S, m, 'avant', n, .78, 2.625, .19, AM, zones=Z, st='large', cote1=True); V.texte(C, S, m, 'avant', d, -.18, 2.625, .15, AM, zones=Z); V.texte(C, S, m, 'arriere', n, 0, 2.43, .17, AM, zones=Z, st='large'); V.texte(C, S, m, 'cote', n, 3.2, 2.50, .15, AM, zones=Z, cotes=(1,), st='large')
    V.texte(C, S, m, 'cote', 'TCL', 2.42 if not v else 4.50, 1.05 if not v else 1.00, .22, BL, zones=Z, st='large', gras=.008, up=.008, cotes=(1, -1) if not v else (-1,)); V.texte(C, S, m, 'avant', 'TCL', 0, 1.055, .11, BL, zones=Z, st='large', gras=.006, up=.006); V.texte(C, S, m, 'arriere', 'TCL', .74, 2.10, .13, BL, zones=Z, st='large', gras=.006, up=.006)
    V.texte(C, S, m, 'cote', num, 5.05, 2.60, .07, BL, zones=Z, lod=1); V.texte(C, S, m, 'arriere', num, 0, 2.63, .07, BL, zones=Z, lod=1)
    if not v: V.texte(C, S, m, 'cote', "MERCI DE MONTER PAR L'AVANT", -2.0, yr + .05, .075, BL, zones=Z, lod=1, cotes=(1,), up=.008)
    V.decal(C, S, m, 'arriere', lambda u, w: sd_poly(np.stack([u, w], 1), R4(-.07, .07, -.10, .10), .01), (.78, .98, .07, .10), (.85, .55, .03), .2, zones=Z, lod=1, up=.006); V.texte(C, S, m, 'arriere', '70', -1.12, .70, .09, NR, zones=(0,), lod=1, st='large')
    # toit : bosse noire du moteur et climatisation (urbain), carénages blancs (périurbain), rétroviseurs, essuie-glaces
    if not v: C.add('det', rb((-5.15, 3.00, 0), (1.45, .46, 2.10), .16, 5), NR); C.add('det', rb((-5.88, 3.02, 0), (.03, .22, 1.2), .01, 1), (.10, .11, .12), lod=1); C.add('paint', rb((.9, 3.00, 0), (2.9, .24, 1.75), .09, 3))
    else: C.add('paint', rb((1.1, 3.00, 0), (3.6, .22, 1.80), .09, 3)); C.add('paint', rb((-3.3, 2.99, 0), (2.4, .18, 1.70), .08, 3))
    for s in (1, -1): C.add('det', tube([(5.60, 2.70, s * 1.08), (5.98, 2.74, s * 1.20), (6.22, 2.62, s * 1.31), (6.24, 2.36, s * 1.34)], .030, 6), NR, lod=2); C.add('det', rb((6.22, 2.16, s * 1.35), (.11, .44, .25), .05, 3), NR); C.add('bright', rb((6.160, 2.16, s * 1.35), (.01, .36, .19), .004, 1), lod=2)
    for z in (-.95, .15): C.add('det', tube([(6.03, 1.14, z), (6.03, 1.20, z + .40), (6.02, 1.24, z + .85)], .010, 5), NR, lod=1)
    C.add('det', rb((0, .40, 0), (10.8, .12, 1.9), .03, 1), DK, lod=2); roues(C, S, S['ax'], .48, 1.275, jumele=(-2.60,)); return C, dict(L=12.0, W=2.55, H=3.23, wb=5.9, wr=.48, plateR=.70, plateF=.47)
G.MODELS.update(bus_tcl=lambda S: tcl(S, 0), bus_tcl2=lambda S: tcl(S, 1))
if __name__ == '__main__':
    for n in ('bus_tcl', 'bus_tcl2'): G.make(n, sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '123')

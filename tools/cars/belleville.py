# « Belleville » — citadine électrique (3,95 m), dessin original : volumes carrés, pavillon contrasté, trois lames de lumière à chaque angle (« persiennes »).
# Inspiration documentée : segment des citadines électriques européennes de 2026 (petit capot, roues aux angles, hayon droit). Aucun logo, aucun modèle copié.
import sys
import numpy as np, moderne as M, cars as c, bastille as B, habitacle as H
from moderne import *
from moderne import zone, pc, sp
from carkit import *

def flanc(S, x, y):
    """flanc droit, épaule plate, ailes carrées en relief : deux « épaulettes » reliées par une porte plus creuse"""
    a0, a1 = S['ax']; hw, xf, xr, wr = S['hw'], S['xf'], S['xr'], S['wr']; u = np.clip((x - a0 + .10) / (xf - a0 + .10), 0, 1.3); v = np.clip((a1 + .05 - x) / (a1 + .05 - xr), 0, 1.3)
    z = hw - .060 * u ** 2.6 - .050 * v ** 2.4 - .046; ye = .905
    z = z - .62 * sp(y - ye, .008) - .055 * np.clip(ye - y, 0, 1) ** 1.2
    for a in (a0, a1):                                                         # aile : contour presque carré, bord adouci
        d = (np.abs((x - a) / .47) ** 5 + np.abs(np.clip(y - wr, 0, 9) / .455) ** 5) ** .2; z = z + .046 * (1 - sm(.90, 1.08, d)) * sm(.12, .26, y)
    mid = sm(a1 + .42, a1 + .58, x) * (1 - sm(a0 - .58, a0 - .42, x)); z = z + .020 * mid * (1 - sm(.315, .350, y))
    return z - .30 * sp(.255 - y, .012)

def lames(x0, x1, y0, dy, pas, e, k=.02): return [([(x0 + i * pas, y0 - i * dy + k * (x0 + i * pas)), (x1, y0 - i * dy + k * x1)], e) for i in range(3)]
visage = dict(noir=[(.49, .772), (1.175, .786), (1.175, .604), (.735, .595)], rn=.014, phare=[(.505, .764), (1.165, .778), (1.165, .612), (.742, .603)], rp=.010, dans=1,
    drl=lames(.565, 1.140, .7360, .0470, .088, .0088), mod=(),
    grilles=[([(-1, .285), (.60, .285), (.60, .405), (-1, .405)], .020, (.315, .345, .375), .0040, 14)], ouies=[([(.74, .290), (.90, .292), (.90, .400), (.74, .400)], .016)], traits=[])
poupe = dict(noir=[(.505, .905), (1.115, .914), (1.115, .716), (.745, .710)], rn=.014, feu=[(.520, .896), (1.105, .905), (1.105, .725), (.752, .719)], rf=.010,
    trait=lames(.575, 1.080, .8650, .0540, .088, .0105), bas=[(-1, .10), (1.40, .10), (1.40, .360), (-1, .360)], rb=.02, cata=(.80, .330),
    decoupes=[([(-1, .205), (.46, .205), (.46, .290), (-1, .290)], .014, 7)], traits=[([(x, .210), (x, .285)], .006, 14) for x in (.15, .30)])

def custode_noire(m, S):
    """poignée avant affleurante ; poignée arrière cachée dans le montant vitré"""
    B.poignees(m, S)

def belleville():
    L, H_ = 3.95, 1.510; xr = -L / 2
    return dict(L=L, W=1.780, H=H_, wb=2.605, fo=.745, yb=.195, wr=.342, rim=.244, tw=.215, recul=.215, bp=-.215, cot=1.30, bw=.10,
        nez=.905, capot=1.000, cowl_y=1.045, ceint=(1.010, 1.018, 1.034), pli=(.850, .02, .010), cf=.20, pf=3.2, cr=.11, prr=3.4, k_coin=.13, k_coin_ar=.10, k_nez=.10, k_aile=.060, k_ep=.030, k_toit=.075, k_mont=.045, k_lun=.045, dome=.010, zd=.44, tum=.25, led=.018, gar=.05, gav=.07,
        pfa=[(.10, -.055), (.185, -.020), (.225, -.002), (.262, -.004), (.300, -.022), (.42, -.018), (.545, 0), (.70, -.004), (.76, -.012), (.84, -.040), (.93, -.13), (1.02, -.28)],
        flanc=flanc, custode=(-1.345, .10), mt=((-1.030, .04),), hay=(.60, .585), affleur=custode_noire, poig=((-.075, .855), (-1.030, .868)), retroviseur=B.retroviseur, jantes=B.jantes, petales=dict(n=8, demi=22.5, base=.55, evase=.12, tourne=0, jeu=.006), toitnoir=1,
        toitr=[(xr + .90, H_ - .010), (xr + .40, H_ - .028), (xr + .12, H_ - .045)], lun=[(.70, .030), (.985, .045), (1.055, .070), (1.370, .150), (1.410, .140), (1.432, .045), (H_, .035)], kb=.86, bl=.07, lunette=(1.075, 1.365), aileron=(xr + .052, 1.436),
        pra=[(.10, .09), (.22, .045), (.32, .008), (.42, 0), (.56, .004), (.64, .016), (.72, .022), (.88, .024), (.98, .034), (1.05, .050)],
        garde=.030, garni=.032, garnih=.95, lame=.262, plF=.470, plR=.640, av=visage, ar=poupe, dpoi=0, ybas=.97, basenette=1, coque_seule=1, finciel=.36, soleil=(.135, .058, -3),
        hab=dict(sol=.300, av=(-.135, .350, .490), ar=(-.900, .355, .500), planche=H.tablette, console=H.accoudoir, volant=dict(lz=.176, ly=.170, e=2 / 2.1, bas=0),
            couleurs=dict(SABLE=(.115, .190, .235), CUIR=(.36, .20, .105), POUTRE=(.66, .655, .63), CLAIR=(.60, .59, .57))))
M.MODELES['belleville'] = belleville
if __name__ == '__main__':
    import os; o = sys.argv[1]; os.makedirs(o, exist_ok=True); lv = sys.argv[2] if len(sys.argv) > 2 else '0'; S = M.make('belleville', o, lv)
    if '0' in lv: H.exporter(M.volume(dict(belleville())), S, o + '/belleville_int.glb')

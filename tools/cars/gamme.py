# Gamme v65 : sept dessins originaux sur la base commune (voir bastille.py et belleville.py). Un segment réel par modèle, une signature lumineuse propre à chacun, aucun logo, aucun modèle copié.
import sys
import numpy as np, moderne as M, cars as c, bastille as B
from moderne import *
from moderne import zone, pc, sp
from carkit import *
from body import curve

def flanc(ye=.90, pe=.055, haut=.70, bas=.075, pav=.080, par=.075, ail=(.034, .042), la=.20, carre=0, creux=(.020, .475, .085), pli=None, han=.02, bdc=(.30, .36, .012), jupe=.275, rexp=1.25, jeu=.42):
    """flanc paramétré : épaule (hauteur, pente), dévers, ailes rondes ou carrées, creux de porte, pli d'éclairage, hanche"""
    def f(S, x, y):
        a0, a1 = S['ax']; hw, xf, xr, wr = S['hw'], S['xf'], S['xr'], S['wr']; u = np.clip((x - a0 + .25) / (xf - a0 + .25), 0, 1.3); v = np.clip((a1 + .15 - x) / (a1 + .15 - xr), 0, 1.3); t = (a0 - x) / 2.8
        z = hw - pav * u ** 2.4 - par * v ** 2.3 - .008 * (x / 1.6) ** 2; e = ye + pe * t; z = z - haut * sp(y - e, .010) - bas * np.clip(e - y, 0, 1) ** rexp
        mid = sm(a1 + jeu, a1 + jeu + .28, x) * (1 - sm(a0 - jeu - .28, a0 - jeu, x)); k, yc, l = creux; z = z - k * mid * np.exp(-((y - yc - .03 * t) / l) ** 2) + bdc[2] * mid * (1 - sm(bdc[0], bdc[1], y))
        for a, kk in ((a0, ail[0]), (a1, ail[1])):
            if carre: d = (np.abs((x - a) / (wr + .13)) ** carre + np.abs(np.clip(y - wr, 0, 9) / (wr + .115)) ** carre) ** (1 / carre); z = z + kk * (1 - sm(.88, 1.08, d)) * sm(.12, .26, y)
            else: r = np.hypot(x - a, (y - wr) * .92) - wr - S['garde']; z = z + kk * np.exp(-(np.clip(r, 0, 9) / la) ** 2) * (1 - sm(-.02, .10, y - e)) * sm(.14, .30, y)
        if pli:                                                                # pli tendu : arête vive au-dessus, lumière au-dessous
            y0, y1, am = pli; yl = y0 + (y1 - y0) * np.clip((a0 - x) / (a0 - a1), -.2, 1.2); q = y - yl; z = z + am * np.where(q > 0, np.exp(-(q / .018) ** 2), np.exp(-(q / .10) ** 2)) * sm(a1 - .5, a1 - .2, x) * (1 - sm(a0 + .1, a0 + .4, x))
        return z + han * np.exp(-((x - a1 + .05) / .50) ** 2) * np.exp(-((y - e) / .10) ** 2) - .30 * sp(jupe - y, .013)
    return f
rect = lambda x0, y0, x1, y1, d=0: [(x0, y0), (x1, y0 + d), (x1, y1 + d), (x0, y1)]
bande = lambda P, h: [(x, y - h) for x, y in P] + [(x, y + h) for x, y in P[::-1]]
def commun(**k):
    D = dict(affleur=B.poignees, retroviseur=B.retroviseur, jantes=B.jantes, dpoi=0, basenette=1, coque_seule=1, k_ep=.036, garnih=1.05); D.update(k); return D

def pigalle():
    """mini-citadine monovolume : dos rond, grandes vitres, gélules verticales"""
    L, H = 3.75, 1.535; xr = -L / 2; X = (.63, .795)
    av = dict(phares=[rect(x - .052, .598, x + .052, .752, .004) for x in X], rp=.050, drl=[([(x, .640), (x, .712)], .024) for x in X], dans=1, mod=(),
        grilles=[([(-1, .300), (.40, .300), (.40, .372), (-1, .372)], .035, (.336,), .0045, 14)], traits=[])
    ar = dict(feux=[rect(x - .048, .720, x + .048, .885, .004) for x in X], rf=.046, trait=[([(x, .762), (x, .843)], .021) for x in X], bas=[(-1, .10), (1.40, .10), (1.40, .345), (-1, .345)], rb=.05, cata=(.74, .318), decoupes=[], traits=[])
    arc = pc([(1.40, .92), (1.05, 1.18), (.60, 1.390), (.10, 1.470), (-.50, 1.470), (-.95, 1.420), (-1.25, 1.325), (-1.45, 1.185), (-1.58, 1.00), (-1.7, .85)])
    return commun(L=L, W=1.720, H=H, wb=2.500, fo=.665, yb=.195, wr=.322, rim=.226, tw=.205, recul=-.035, bp=-.050, cot=1.50, bw=.20, nez=.885, capot=.965, cowl_y=1.005, ceint=(.965, .972, .990), pli=(.83, .02, .01),
        cf=.36, pf=2.1, cr=.24, prr=2.3, k_coin=.26, k_coin_ar=.22, k_nez=.17, k_aile=.11, k_toit=.13, k_mont=.08, k_lun=.09, dome=.004, zd=.42, tum=.30, gar=.09,
        flanc=flanc(ye=.86, pe=.03, haut=.66, ail=(.040, .046), la=.17, creux=(.012, .50, .10), han=.012, jeu=.32), arc=arc, custode=(-1.9, .5), mt=((-.985, .06),), hay=(.52, .555), poig=((.090, .835), (-.945, .845)),
        petales=dict(n=6, demi=30, base=.44, evase=.30, tourne=.22, jeu=.010), toitnoir=1, toitr=[(xr + 1.05, H - .018), (xr + .55, H - .080), (xr + .22, H - .165)], lun=[(.70, .035), (.940, .070), (1.02, .125), (1.300, .285), (1.345, .275), (1.372, .190), (H, .18)], kb=.76, bl=.13, lunette=(1.030, 1.315), aileron=(xr + .268, 1.350),
        pra=[(.10, .13), (.22, .065), (.32, .016), (.42, 0), (.56, .002), (.68, .010), (.80, .024), (.90, .040), (1.05, .075)], garde=.026, garni=.022, lame=.258, plF=.455, plR=.575, hab=dict(sol=.300, ar=(-.935, .335, .470), av=(0, .335, .480), planche='tablette', console='accoudoir', ya=.700, volant=dict(lz=.176, ly=.170, e=2 / 2.1, bas=0), couleurs=dict(SABLE=(.52, .47, .42), CUIR=(.42, .16, .13), POUTRE=(.60, .27, .24), CLAIR=(.60, .59, .57), ANTH=(.10, .10, .105))),
        av=av, ar=ar, ybas=.93, finciel=.40)

def lumiere():
    """berline électrique : capot court, pavillon tendu, coffre tronqué ; perforations lumineuses comme sur une pellicule"""
    L, H = 4.75, 1.425; xr = -L / 2; P = lambda x: .690 + .030 * np.clip((x - .45) / .8, 0, 1)
    av = dict(noir=bande([(.40, P(.40)), (.80, P(.80)), (1.10, P(1.1)), (1.30, P(1.3) + .004)], .024), rn=.010, phare=bande([(.415, P(.415)), (.80, P(.80)), (1.10, P(1.1)), (1.285, P(1.285) + .003)], .0185), rp=.006, dans=1,
        drl=[([(x, P(x)), (x + .044, P(x + .044))], .0112) for x in np.arange(.445, 1.26, .098)], mod=(), grilles=[([(-1, .262), (.78, .262), (.70, .335), (-1, .345)], .014, (.302,), .0045, 14)], ouies=[([(.98, .300), (1.09, .310), (1.16, .485), (1.10, .490)], .010)], traits=[])
    ar = dict(noir=[(-1, .770), (.70, .772), (1.33, .790), (1.31, .842), (.70, .830), (-1, .828)], rn=.012, feu=[(-1, .778), (.70, .780), (1.315, .797), (1.30, .834), (.70, .822), (-1, .820)], rf=.006, trait=[([(x, .7995 + .012 * max(0, x - .7) / .6), (x + .052, .7995 + .012 * max(0, x - .65) / .6)], .0108) for x in np.arange(.030, 1.25, .110)],
        bas=[(-1, .10), (1.40, .10), (1.40, .300), (1.10, .330), (.80, .385), (-1, .385)], rb=.03, cata=(.96, .350), decoupes=[([(-1, .205), (.58, .205), (.66, .295), (-1, .295)], .014, 7)], traits=[([(x, .212), (x, .290)], .006, 14) for x in (.14, .30, .46)])
    arc = pc([(1.60, .84), (1.20, 1.10), (.70, 1.270), (.20, 1.335), (-.35, 1.330), (-.90, 1.255), (-1.30, 1.140), (-1.58, 1.010), (-1.75, .88)])
    return commun(L=L, W=1.860, H=H, wb=2.900, fo=.850, yb=.170, wr=.345, rim=.258, tw=.240, recul=.215, bp=-.130, cot=2.02, bw=.21, nez=.810, capot=.905, cowl_y=.965, ceint=(.915, .935, .985), pli=(.76, .05, .01), berline=1, malle=1.035, becquet=.030, k_malle=.060, nlun=-.35,
        cf=.30, pf=2.2, cr=.20, prr=2.5, k_coin=.24, k_nez=.16, k_toit=.11, dome=.010, zd=.46, flanc=flanc(ye=.785, pe=.070, haut=.70, ail=(.036, .046), la=.21, creux=(.026, .42, .085), han=.030, jupe=.235), arc=arc, custode=(-2.2, .5), mt=(), hay=(.62, .60), poig=((.170, .765), (-.900, .795)),
        petales=dict(n=10, demi=18, base=.50, evase=.06, tourne=.30, jeu=.004), toitnoir=1, toitr=[(xr + 1.85, H - .030), (xr + 1.30, H - .110), (xr + .82, H - .225)], lun=[(.80, .15), (1.00, .22), (1.06, .33), (1.14, .55), (1.22, .82), (1.32, 1.24), (1.40, 1.62)], kb=.42, bl=.15, lunette=(1.065, 1.300), aileron=(xr + .030, 1.016),
        pra=[(.10, .10), (.22, .050), (.32, .010), (.42, 0), (.55, .006), (.66, .022), (.76, .040), (.86, .030), (.96, .022), (1.06, .040)], garde=.024, garni=None, lame=.228, plF=.425, plR=.640, hab=dict(sol=.245, ar=(-1.000, .385, .530), av=(0, .365, .520), planche='planche', console='console', ya=.600, volant=dict(lz=.180, ly=.160), couleurs=dict(SABLE=(.50, .485, .46), ANTH=(.21, .215, .225), CLAIR=(.60, .59, .57))),
        av=av, ar=ar, ybas=.90, finciel=.90)

def vauban():
    """SUV hybride carré : murs droits, montants épais, chevrons lumineux de bastion"""
    L, H = 4.55, 1.715; xr = -L / 2
    av = dict(noir=[(-1, .562), (1.115, .566), (1.115, .738), (-1, .734)], rn=.016, phare=rect(.665, .574, 1.105, .728, .003), rp=.012, dans=1, drl=[([(.735, .704), (1.030, .652), (.735, .598)], .0115)], mod=[(.700, .638, .070, .030, 0)],
        grilles=[([(-1, .578), (.625, .578), (.625, .718), (-1, .718)], .012, (.613, .648, .683), .0060, 2), ([(-1, .300), (.72, .300), (.72, .410), (-1, .410)], .014, (.338, .374), .0060, 14)], ouies=[(rect(.84, .305, 1.00, .405), .014)], traits=[])
    ar = dict(noir=rect(.700, .672, 1.090, .915, .004), rn=.016, feu=rect(.712, .682, 1.080, .905, .004), rf=.012, trait=[([(.775, .872), (1.020, .796), (.775, .716)], .0125)], bas=[(-1, .10), (1.40, .10), (1.40, .400), (-1, .400)], rb=.02, cata=(.80, .360), decoupes=[([(-1, .225), (.50, .225), (.50, .320), (-1, .320)], .014, 7)], traits=[])
    return commun(L=L, W=1.900, H=H, wb=2.720, fo=.830, yb=.245, wr=.378, rim=.262, tw=.245, recul=.300, bp=-.215, cot=1.02, bw=.075, nez=1.020, capot=1.140, cowl_y=1.180, ceint=(1.130, 1.136, 1.150), pli=(.95, .02, .01),
        cf=.16, pf=3.8, cr=.09, prr=4.0, k_coin=.10, k_coin_ar=.08, k_nez=.075, k_aile=.050, k_ep=.026, k_toit=.060, k_mont=.040, k_lun=.040, dome=.022, zd=.40, tum=.17, led=.016, gar=.03, gav=.05,
        pfa=[(.10, -.060), (.185, -.022), (.225, -.002), (.262, -.004), (.300, -.022), (.42, -.018), (.545, 0), (.70, -.002), (.79, -.006), (.86, -.030), (.93, -.10), (1.02, -.25)],
        flanc=flanc(ye=1.040, pe=.012, haut=.58, bas=.045, pav=.050, par=.040, ail=(.052, .052), carre=6, creux=(.014, .56, .12), han=0, bdc=(.40, .44, .020), jupe=.32, jeu=.46), custode=(-1.420, .0), mt=((-1.155, .0),), hay=(.60, .60), poig=((-.075, .965), (-1.090, .972)),
        petales=dict(n=5, demi=36, base=.42, evase=.16, tourne=0, jeu=.010, sombre=1), toitr=[(xr + 1.0, H - .008), (xr + .45, H - .020), (xr + .12, H - .034)], lun=[(.80, .025), (1.095, .035), (1.165, .055), (1.570, .115), (1.615, .105), (1.640, .040), (H, .03)], kb=.90, bl=.05, lunette=(1.200, 1.575), aileron=(xr + .046, 1.644),
        pra=[(.10, .09), (.22, .045), (.32, .008), (.42, 0), (.60, .004), (.72, .018), (.95, .018), (1.05, .030)], garde=.036, garni=.055, lame=.330, plF=.530, plR=.560, hab=dict(sol=.400, ar=(-.955, .385, .540), av=(0, .375, .530), planche='robuste', console='console', ya=.810, volant=dict(lz=.184, ly=.178, e=2 / 2.2), couleurs=dict(SABLE=(.165, .19, .13), CUIR=(.30, .17, .08), ANTH=(.075, .076, .078), CLAIR=(.42, .42, .41))),
        soleil=(.145, .058, -3), av=av, ar=ar, ybas=1.06, finciel=.34, barres=(.02, -1.70), barresnoires=1)

def eclipse():
    """grande berline sportive électrique : très basse, croissants de lumière, ailes marquées"""
    L, H = 4.98, 1.395; xr = -L / 2; A = [(.56, .612), (.74, .664), (.95, .700), (1.16, .716), (1.32, .706), (1.40, .672)]; A = [tuple(q) for q in curve(A, 14)]; Rr = [(.10, .800), (.40, .834), (.75, .852), (1.05, .846), (1.26, .812), (1.33, .770)]; Rr = [tuple(q) for q in curve(Rr, 18)]
    av = dict(phare=bande(A, .019), rp=.006, dans=1, drl=[(A[1:-1], .0085)], mod=(), grilles=[([(-1, .215), (.62, .215), (.72, .262), (.60, .325), (-1, .330)], .014, (.250, .288), .0045, 14)], ouies=[([(.80, .240), (.97, .252), (1.12, .450), (1.05, .490), (.92, .385)], .014)], traits=[([(.90, .288), (1.04, .440)], .0060, 14)])
    ar = dict(noir=bande(Rr, .030), rn=.012, feu=bande(Rr, .023), rf=.007, trait=[(Rr[1:-1], .0125)], bas=[(-1, .10), (1.40, .10), (1.40, .270), (1.15, .310), (.96, .420), (.60, .450), (-1, .450)], rb=.03, cata=(1.12, .345), decoupes=[([(-1, .185), (.66, .185), (.76, .345), (-1, .345)], .016, 7)], traits=[([(x, .192), (x, .338)], .0065, 14) for x in (.12, .27, .42, .57)])
    arc = pc([(1.65, .80), (1.20, 1.045), (.70, 1.230), (.20, 1.302), (-.35, 1.296), (-.90, 1.215), (-1.30, 1.105), (-1.62, .965), (-1.78, .84)])
    return commun(L=L, W=1.970, H=H, wb=2.930, fo=.940, yb=.150, wr=.362, rim=.282, tw=.280, recul=.420, bp=-.200, cot=2.12, bw=.22, nez=.770, capot=.860, cowl_y=.930, ceint=(.880, .900, .955), pli=(.74, .05, .01), berline=1, malle=.985, becquet=.026, k_malle=.060, nlun=-.35,
        cf=.36, pf=2.1, cr=.26, prr=2.3, k_coin=.25, k_nez=.15, k_toit=.12, dome=.020, zd=.42, flanc=flanc(ye=.755, pe=.060, haut=.66, bas=.090, pav=.100, par=.090, ail=(.058, .074), la=.18, creux=(.042, .41, .090), han=.050, jupe=.215), arc=arc, custode=(-2.3, .5), mt=(), hay=(.60, .58), poig=((.090, .735), (-.980, .765)),
        petales=dict(n=5, demi=36, base=.30, evase=.12, tourne=.16, jeu=.006, sombre=1), toitnoir=1, toitr=[(xr + 2.00, H - .028), (xr + 1.40, H - .112), (xr + .90, H - .235)], lun=[(.78, .16), (.955, .24), (1.02, .38), (1.10, .62), (1.18, .92), (1.28, 1.36), (1.37, 1.76)], kb=.40, bl=.16, lunette=(1.030, 1.268), aileron=(xr + .030, .966),
        pra=[(.10, .12), (.20, .060), (.30, .016), (.42, 0), (.55, .010), (.68, .036), (.78, .050), (.88, .036), (.96, .026), (1.06, .050)], garde=.022, garni=None, lame=.196, plF=.390, plR=.560, hab=dict(sol=.215, ar=(-1.020, .390, .520), av=(0, .385, .530), planche='sport', baquet=1, console='console', ya=.570, volant=dict(lz=.180, ly=.158, e=2 / 2.7), couleurs=dict(SABLE=(.30, .045, .055), CUIR=(.30, .045, .055), ANTH=(.040, .041, .045), CLAIR=(.42, .42, .41))),
        av=av, ar=ar, ybas=.87, finciel=1.00)

def kyoto():
    """SUV hybride : surfaces pliées comme un origami, optiques en deux éclats triangulaires"""
    L, H = 4.60, 1.675; xr = -L / 2; T1 = [(.44, .736), (1.27, .786), (.98, .694)]; T2 = [(1.030, .678), (1.290, .764), (1.255, .622)]; R1 = [(.40, .872), (1.26, .905), (.98, .800)]; R2 = [(1.010, .782), (1.285, .884), (1.250, .720)]
    av = dict(phares=[T1, T2], rp=.004, dans=1, drl=[([(.56, .7395), (1.215, .7785)], .0068), ([(1.268, .742), (1.240, .645)], .0068)], mod=[(.905, .706, .062, .026, .22)],
        grilles=[([(-1, .455), (.52, .455), (.66, .625), (.50, .662), (-1, .662)], .010, (.488, .522, .556, .590, .624), .0062, 14), ([(-1, .285), (.70, .285), (.60, .375), (-1, .375)], .012, (.315, .345), .0050, 14)], ouies=[([(.86, .300), (1.10, .310), (1.02, .430)], .010)], traits=[])
    ar = dict(feux=[R1, R2], rf=.004, trait=[([(.66, .864), (1.17, .882)], .0125), ([(1.240, .836), (1.226, .768)], .0140)], bas=[(-1, .10), (1.40, .10), (1.40, .375), (1.05, .395), (.85, .470), (-1, .470)], rb=.01, cata=(.92, .372), decoupes=[([(-1, .215), (.52, .215), (.62, .330), (-1, .330)], .010, 7)], traits=[])
    return commun(L=L, W=1.880, H=H, wb=2.695, fo=.900, yb=.230, wr=.370, rim=.262, tw=.240, recul=.335, bp=-.200, cot=1.62, bw=.15, nez=.985, capot=1.105, cowl_y=1.160, ceint=(1.100, 1.125, 1.195), pli=(.90, .05, .01),
        cf=.27, pf=2.5, cr=.16, prr=2.8, k_coin=.12, k_coin_ar=.11, k_nez=.085, k_aile=.055, k_ep=.026, k_toit=.070, k_mont=.045, k_lun=.040, dome=.026, zd=.38, tum=.33,
        flanc=flanc(ye=.965, pe=.070, haut=.64, bas=.070, ail=(.040, .046), carre=3.2, creux=(.012, .50, .10), pli=(.800, .890, .020), han=.016, bdc=(.37, .41, .016), jupe=.30, jeu=.44), custode=(-1.435, .62), mt=((-1.215, .10),), hay=(.60, .62), poig=((-.060, .945), (-1.050, .985)),
        petales=dict(n=9, demi=20, base=.42, evase=.02, tourne=.10, jeu=.005), toitr=[(xr + 1.0, H - .022), (xr + .45, H - .068), (xr + .20, H - .104)], lun=[(.80, .030), (1.120, .060), (1.20, .110), (1.450, .275), (1.500, .265), (1.525, .160), (H, .15)], kb=.80, bl=.10, lunette=(1.215, 1.465), aileron=(xr + .176, 1.518),
        pra=[(.10, .11), (.22, .055), (.32, .012), (.42, 0), (.56, .004), (.66, .030), (.78, .036), (.88, .016), (.98, .024), (1.08, .045)], garde=.034, garni=.058, lame=.300, plF=.415, plR=.610, hab=dict(sol=.375, ar=(-.955, .385, .535), av=(0, .370, .525), planche='robuste', console='console', ya=.785, volant=dict(lz=.182, ly=.176, e=2 / 2.1), couleurs=dict(SABLE=(.36, .33, .29), CUIR=(.38, .30, .22), ANTH=(.085, .080, .076), CLAIR=(.60, .59, .57))),
        soleil=(.145, .058, -3), av=av, ar=ar, ybas=1.05, finciel=.46, barres=(-.02, -1.55), barresnoires=1)

def benne(m, S):
    """fond et flancs de benne en revêtement noir ; joint de cabine"""
    xa, xb, zb, yb = S['benne']; q = lambda m: np.minimum(np.minimum(m.P[:, 0] - xa + .012, xb + .012 - m.P[:, 0]), np.minimum(zb + .012 - m.P[:, 2], float(S['malle']) - .030 - m.P[:, 1])); zone(m, 'sideA', lambda Q: q(m), 2, only=(0, 3))
    B.poignees(m, S)
def montana():
    """pick-up double cabine : face haute, ligne d'horizon lumineuse, benne ouverte"""
    L, H = 5.85, 1.940; xr = -L / 2; xc = -1.115
    av = dict(noir=[(-1, .480), (.72, .480), (.76, .535), (1.120, .545), (1.120, .752), (-1, .752)], rn=.016, phares=[[(-1, .716), (1.108, .716), (1.108, .744), (-1, .744)], rect(.800, .572, 1.108, .704)], rp=.008, dans=1,
        drl=[([(-.1, .730), (1.090, .730)], .0062), ([(.822, .690), (1.086, .690)], .0058)], mod=[(.826, .592, .110, .066, 0), (.970, .592, .110, .066, 0)],
        grilles=[([(-1, .494), (.700, .494), (.748, .550), (.748, .702), (-1, .702)], .012, (.532, .598, .664), .0145, 14), ([(-1, .270), (.70, .270), (.70, .355), (-1, .355)], .014, (.312,), .0060, 14)], ouies=[(rect(.86, .275, 1.02, .350), .014)], traits=[])
    ar = dict(noir=rect(.800, .600, 1.090, .905), rn=.014, feu=rect(.810, .610, 1.080, .895), rf=.010, trait=[(rect(.845, .800, 1.045, .800)[:2], .030), (rect(.845, .700, 1.045, .700)[:2], .030)], bas=[(-1, .10), (1.40, .10), (1.40, .395), (-1, .395)], rb=.02, cata=(.80, .350), decoupes=[], traits=[])
    return commun(L=L, W=2.030, H=H, wb=3.660, fo=.955, yb=.330, wr=.415, rim=.268, tw=.285, recul=.430, bp=.120, cot=1.30, bw=.11, nez=1.160, capot=1.270, cowl_y=1.310, ceint=(1.265, 1.270, 1.285), pli=(1.05, .02, .01), berline=1, malle=1.340, becquet=.004,
        cf=.15, pf=3.6, cr=.08, prr=4.5, k_coin=.10, k_coin_ar=.07, k_nez=.085, k_aile=.060, k_ep=.030, k_malle=.030, k_toit=.075, k_mont=.045, k_lun=.040, dome=.036, zd=.38, tum=.20, led=.020, gar=.02, gav=.06,
        pfa=[(.10, -.045), (.185, -.012), (.225, 0), (.262, 0), (.300, -.016), (.42, -.020), (.545, -.012), (.70, -.008), (.79, -.010), (.86, -.030), (.93, -.10), (1.02, -.25)],
        flanc=flanc(ye=1.170, pe=.010, haut=.62, bas=.050, pav=.055, par=.030, ail=(.060, .060), carre=5, creux=(.020, .72, .14), han=0, bdc=(.50, .54, .014), jupe=.40, jeu=.50), custode=(-.960, .06), mt=((-.900, .06),), hay=(.77, .56), porte_ar=-1.010, poig=((.260, 1.085), (-.840, 1.090)),
        petales=dict(n=6, demi=30, base=.40, evase=.14, tourne=0, jeu=.010), toitr=[(xc + .9, H - .006), (xc + .3, H - .022), (xc - .05, H - .040)], lun=[(1.20, -xr + xc - .02), (1.40, -xr + xc), (1.75, -xr + xc + .050), (H, -xr + xc + .080)], kb=.95, bl=.03, lunette=(1.390, 1.790), aileron=(xc + .052, 1.872),
        benne=(xr + .075, xc - .060, .800, .905), pra=[(.10, .06), (.26, .030), (.34, .004), (.45, 0), (.70, .012), (1.0, .012), (1.2, .012)], garde=.050, garni=.050, lame=.400, plF=.440, plR=.620, hab=dict(sol=.520, ar=(-.480, .440, .600), av=(0, .430, .580), planche='robuste', console='console', ya=.930, finporte=-.980, volant=dict(lz=.190, ly=.186, e=2 / 2.05), couleurs=dict(SABLE=(.27, .135, .062), CUIR=(.27, .135, .062), ANTH=(.060, .058, .056), CLAIR=(.60, .59, .57))),
        soleil=(.145, .058, -3), av=av, ar=ar, ybas=1.20, finciel=1.95, xant=-.62, affleur=benne)

def mirage():
    """coupé 2+2 : long capot, cabine reculée, doubles barres obliques"""
    L, H = 4.45, 1.315; xr = -L / 2; B2 = lambda x, y0, y1, w=.064, k=.150: [(x, y0), (x + w, y0), (x + w + k, y1), (x + k, y1)]
    av = dict(phares=[B2(.60, .600, .706), B2(.745, .608, .714)], rp=.006, dans=1, drl=[([(.660, .616), (.755, .690)], .0125), ([(.805, .624), (.900, .698)], .0125)], mod=(), grilles=[([(-1, .215), (.54, .215), (.64, .270), (.52, .395), (-1, .400)], .014, (.262, .306, .350), .0045, 14)], ouies=[([(.72, .235), (.90, .244), (.97, .385), (.80, .372)], .014)], traits=[])
    ar = dict(feux=[B2(.54, .735, .850, .098, .170), B2(.735, .743, .858, .098, .170)], rf=.008, trait=[([(.628, .757), (.720, .829)], .0205), ([(.823, .765), (.915, .837)], .0205)], bas=[(-1, .10), (1.40, .10), (1.40, .270), (1.05, .300), (.84, .410), (-1, .430)], rb=.03, cata=(.98, .335), decoupes=[([(-1, .185), (.42, .185), (.50, .330), (-1, .330)], .014, 7)], traits=[([(x, .192), (x, .322)], .0065, 14) for x in (.13, .29)])
    arc = pc([(.95, .80), (.62, .99), (.25, 1.150), (-.15, 1.222), (-.55, 1.210), (-.95, 1.115), (-1.22, .995), (-1.40, .86)])
    return commun(L=L, W=1.860, H=H, wb=2.610, fo=.880, yb=.150, wr=.345, rim=.264, tw=.260, recul=.660, bp=-.620, cot=1.78, bw=.20, nez=.760, capot=.865, cowl_y=.930, ceint=(.880, .895, .945), pli=(.74, .05, .01), berline=1, malle=.985, becquet=.036, k_malle=.060, nlun=-.35, portes=2,
        cf=.34, pf=2.2, cr=.25, prr=2.3, k_coin=.24, k_nez=.13, k_toit=.10, dome=.030, zd=.36, flanc=flanc(ye=.755, pe=.055, haut=.66, bas=.085, pav=.095, par=.085, ail=(.050, .078), la=.18, creux=(.036, .41, .085), han=.056, jupe=.215), arc=arc, custode=(-1.8, .5), mt=(), hay=(.56, .56), poig=((-.430, .745),),
        petales=dict(n=7, demi=25.7, base=.30, evase=.10, tourne=0, jeu=.006), toitr=[(xr + 1.75, H - .012), (xr + 1.25, H - .085), (xr + .78, H - .215)], lun=[(.78, .16), (.955, .22), (1.01, .34), (1.08, .56), (1.15, .82), (1.23, 1.16), (1.30, 1.52)], kb=.44, bl=.15, lunette=(1.020, 1.205), aileron=(xr + .030, .966),
        pra=[(.10, .12), (.20, .060), (.30, .016), (.42, 0), (.55, .010), (.68, .036), (.78, .046), (.88, .032), (.96, .026), (1.06, .050)], garde=.022, garni=None, lame=.196, plF=.395, plR=.560, hab=dict(sol=.215, ar=(-1.000, .300, .420), av=(0, .360, .500), planche='sport', baquet=1, console='console', ya=.570, levier=1, volant=dict(lz=.176, ly=.170, e=2 / 2.1), couleurs=dict(SABLE=(.055, .056, .060), CUIR=(.46, .15, .05), ANTH=(.045, .045, .048), CLAIR=(.42, .42, .41))),
        soleil=(.145, .058, -3), av=av, ar=ar, ybas=.87, finciel=.98, pots=((.60, .262, .050, .040),))

NOUVEAUX = dict(pigalle=pigalle, lumiere=lumiere, vauban=vauban, eclipse=eclipse, kyoto=kyoto, montana=montana, mirage=mirage); M.MODELES.update(NOUVEAUX)
def feux(sortie):
    import json; j = json.load(open(sortie))
    for n, f in NOUVEAUX.items(): j[n] = M.construire(dict(f(), feux_seuls=1), 1, False); print(n, {k: len(v['f']) // 3 for k, v in j[n].items()})
    json.dump(j, open(sortie, 'w'), separators=(',', ':'))
if __name__ == '__main__' and sys.argv[1] == 'feux': feux(sys.argv[2])
elif __name__ == '__main__':
    import os; o = sys.argv[1]; os.makedirs(o, exist_ok=True); lv = sys.argv[3] if len(sys.argv) > 3 else '0'
    for n in (NOUVEAUX if sys.argv[2] == 'all' else sys.argv[2].split(',')):
        S = M.make(n, o, lv)
        if '0' in lv and 'sansint' not in sys.argv: import habitacle, json; R = habitacle.exporter(M.volume(dict(NOUVEAUX[n](), dw=S['hw'] - NOUVEAUX[n]()['W'] / 2)), S, f'{o}/{n}_int.glb'); json.dump(R, open(f'{o}/{n}.json', 'w'))

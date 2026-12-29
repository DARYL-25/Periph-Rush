# Parc français (v65) : versions originales des segments les plus répandus en France (ventes 2025-2026 PFA / AAA Data, parc en circulation).
# Un segment réel par modèle, noté en tête de fonction ; dessin, signature lumineuse et habitacle propres au jeu, aucun logo, aucun modèle copié.
import sys
import numpy as np, moderne as M, cars as c, bastille as B
from moderne import *
from moderne import zone, pc, sp
from carkit import *
from gamme import flanc, rect, bande, commun
NOIR_, CL = (.018, .018, .02), (.60, .59, .57)

def bicorps(L, H, la=.14, ch=(.020, .060, .095), **k):
    """hayon et bas de pavillon déduits de la longueur, de la hauteur et de l'avancée de becquet la"""
    xr = -L / 2; b = k['ceint'][2]; ye = H - ch[2]; yt = ye - .046; D = dict(L=L, H=H, toitr=[(xr + 1.0, H - ch[0]), (xr + .50, H - ch[1]), (xr + la + .04, ye)], lun=[(.70, .032), (b - .075, .055), (b + .005, .100), (yt - .075, la + .115), (yt - .025, la + .105), (yt, la), (H, la - .010)], kb=.80, bl=.10, lunette=(b + .022, yt - .060), aileron=(xr + la + .016, yt - .007), finciel=.42 + la * .4); D.update(k); return commun(**D)
def hab(pal, planche='planche', console='console', **k): return dict(dict(av=(0, .355, .505), planche=planche, console=console, couleurs=pal), **k)

def rivoli():
    """citadine polyvalente 5 portes, segment B (référence de marché : Renault Clio V)"""
    a = [(.46, .672), (.80, .706), (1.02, .728), (1.20, .742)]
    av = dict(phare=[(.44, .664), (.80, .690), (1.16, .664), (1.27, .700), (1.24, .762), (1.00, .748), (.78, .722)], rp=.008, dans=1, drl=[(a, .0070), ([(.80, .6995), (.98, .690), (1.14, .681)], .0060)], mod=[(.99, .7005, .055, .022, .06), (1.075, .7030, .055, .022, .08)],
        grilles=[([(-1, .622), (.38, .624), (.42, .648), (-1, .652)], .010, (.637,), .0042, 14), ([(-1, .285), (.56, .285), (.68, .345), (.54, .440), (-1, .445)], .014, (.318, .350, .382, .414), .0042, 14)], ouies=[([(.88, .290), (1.03, .300), (1.08, .420), (1.02, .425)], .010)], traits=[])
    ar = dict(feu=[(.50, .806), (.82, .812), (1.26, .842), (1.25, .900), (.98, .904), (.60, .866)], rf=.008, trait=[([(.58, .8435), (.92, .8735), (1.20, .8820)], .0080), ([(.80, .8300), (1.215, .8570)], .0080)], bas=[(-1, .10), (1.40, .10), (1.40, .270), (1.0, .300), (.72, .370), (-1, .370)], rb=.03, cata=(.86, .335), decoupes=[([(-1, .200), (.46, .200), (.52, .285), (-1, .285)], .014, 7)], traits=[])
    return bicorps(4.05, 1.440, la=.17, ch=(.036, .092, .135), W=1.795, wb=2.585, fo=.835, yb=.165, wr=.324, rim=.236, tw=.215, recul=.260, bp=-.200, cot=1.82, bw=.17, nez=.835, capot=.945, cowl_y=1.000, ceint=(.950, .975, 1.050), pli=(.80, .05, .01), cf=.28, pf=2.3, cr=.18, prr=2.6, k_coin=.20, k_nez=.13, dome=.016,
        flanc=flanc(ye=.845, pe=.075, haut=.68, bas=.075, ail=(.034, .044), creux=(.026, .42, .080), han=.030, jupe=.235), custode=(-1.405, .62), mt=((-1.160, .12),), hay=(.60, .62), poig=((-.060, .800), (-1.010, .850)), petales=dict(n=5, demi=36, base=.36, evase=.22, tourne=.05, jeu=.008), garde=.024, garni=None, lame=.225, plF=.385, plR=.680, av=av, ar=ar, ybas=.93,
        hab=hab(dict(SABLE=(.20, .205, .215), CLAIR=CL), sol=.255, ar=(-.930, .350, .490), ya=.660))

def auteuil():
    """citadine 5 portes nerveuse, segment B (référence de marché : Peugeot 208)"""
    z = [(.62, .705), (.80, .7265), (.88, .7000), (1.06, .7230), (1.13, .6960), (1.24, .7090)]
    av = dict(phare=[(.54, .688), (.86, .678), (1.29, .684), (1.31, .738), (1.10, .754), (.60, .728)], rp=.005, dans=1, drl=[(z, .0068)], mod=[(.66, .6905, .10, .013, .02)],
        grilles=[([(-1, .420), (.50, .420), (.60, .520), (.48, .640), (-1, .652)], .012, (.450, .486, .522, .558, .594, .628), .0050, 14), ([(-1, .262), (.66, .262), (.60, .330), (-1, .335)], .010, (.298,), .0045, 14)], ouies=[([(.86, .275), (1.02, .285), (1.10, .440), (1.02, .450)], .010)], traits=[])
    zr = [(.44, .838), (.66, .838), (.74, .815), (.92, .850), (1.00, .822), (1.22, .858)]
    ar = dict(noir=[(-1, .790), (.80, .790), (1.30, .800), (1.28, .888), (.80, .876), (-1, .872)], rn=.010, feu=[(.40, .798), (.80, .798), (1.28, .808), (1.265, .878), (.80, .868), (.40, .866)], rf=.006, trait=[(zr, .0082)], bas=[(-1, .10), (1.40, .10), (1.40, .260), (1.05, .290), (.82, .400), (-1, .400)], rb=.01, cata=(.95, .330), decoupes=[([(-1, .200), (.50, .200), (.60, .300), (-1, .300)], .008, 7)], traits=[])
    return bicorps(4.06, 1.430, la=.13, ch=(.030, .072, .104), W=1.765, wb=2.540, fo=.850, yb=.165, wr=.326, rim=.240, tw=.215, recul=.330, bp=-.225, cot=1.76, bw=.15, nez=.840, capot=.950, cowl_y=1.005, ceint=(.955, .970, 1.035), pli=(.80, .05, .01), cf=.24, pf=2.7, cr=.15, prr=3.0, k_coin=.13, k_nez=.095, k_aile=.060, k_ep=.028, k_toit=.070, dome=.024, zd=.40,
        flanc=flanc(ye=.835, pe=.065, haut=.68, bas=.070, ail=(.040, .046), la=.18, creux=(.018, .42, .080), pli=(.690, .800, .018), han=.018, jupe=.235), custode=(-1.340, .30), mt=(), hay=(.60, .62), poig=((-.085, .815), (-.990, .845)), petales=dict(n=10, demi=18, base=.30, evase=.26, tourne=0, jeu=.006, sombre=0), garde=.026, garni=.020, garnih=.95, lame=.222, plF=.360, plR=.705, av=av, ar=ar, ybas=.93,
        hab=hab(dict(SABLE=(.055, .057, .062), CUIR=(.30, .42, .10), ANTH=(.055, .056, .060), CLAIR=CL), planche='sport', sol=.255, ar=(-.920, .345, .485), ya=.655, volant=dict(lz=.172, ly=.146, e=2 / 2.7)))

def republique():
    """citadine économique spacieuse, dessin simple et solide (référence de marché : Dacia Sandero)"""
    av = dict(phare=[(.56, .628), (1.20, .640), (1.23, .738), (.56, .722)], rp=.016, dans=1, drl=[([(.62, .702), (1.17, .7155)], .0085), ([(.62, .650), (1.17, .6600)], .0085)], mod=[(.72, .6655, .075, .024, .02), (.90, .6690, .075, .024, .02)],
        grilles=[([(-1, .618), (.50, .622), (.50, .708), (-1, .708)], .012, (.648, .680), .0060, 14), ([(-1, .285), (.66, .285), (.66, .395), (-1, .400)], .020, (.322, .358), .0055, 14)], ouies=[(rect(.82, .300, .98, .385), .030)], traits=[])
    ar = dict(feu=[(.74, .740), (1.20, .750), (1.19, .900), (.84, .892)], rf=.018, trait=[([(.86, .862), (1.14, .868)], .0130), ([(.82, .785), (1.15, .792)], .0130)], bas=[(-1, .10), (1.40, .10), (1.40, .345), (-1, .345)], rb=.03, cata=(.80, .315), decoupes=[], traits=[])
    return bicorps(4.09, 1.500, la=.11, ch=(.022, .058, .088), W=1.840, wb=2.605, fo=.840, yb=.190, wr=.322, rim=.214, tw=.205, recul=.285, bp=-.200, cot=1.62, bw=.15, nez=.880, capot=.995, cowl_y=1.050, ceint=(1.000, 1.012, 1.060), pli=(.83, .04, .01), cf=.24, pf=2.6, cr=.15, prr=2.9, k_coin=.17, k_nez=.12, dome=.020,
        flanc=flanc(ye=.885, pe=.045, haut=.64, bas=.060, ail=(.036, .038), la=.17, creux=(.016, .46, .10), han=.008, jupe=.265), custode=(-1.375, .30), mt=((-1.180, .10),), hay=(.60, .62), affleur=None, retro=('det', NOIR_), petales=dict(n=12, demi=15, base=.55, evase=.16, tourne=0, jeu=.003), garde=.030, garni=.030, garnih=.95, lame=.265, plF=.435, plR=.710, av=av, ar=ar, ybas=.96,
        hab=hab(dict(SABLE=(.13, .15, .175), CUIR=(.13, .15, .175), ANTH=(.075, .076, .080), CLAIR=(.50, .50, .49)), planche='robuste', console='accoudoir', sol=.285, ar=(-.955, .360, .500), av=(0, .355, .495), ya=.700, volant=dict(lz=.180, ly=.176, e=2 / 2.05)))

def madeleine():
    """citadine hybride nouvelle génération, allure de petit coupé (référence de marché : Renault Clio VI)"""
    X = np.arange(.70, 1.16, .098); y0 = lambda x: .652 + .035 * (x - .6)
    av = dict(phare=[(.58, .640), (1.24, .662), (1.27, .742), (.62, .722)], rp=.008, dans=1, drl=[([(x, y0(x) + .014), (x + .004, y0(x) + .060)], .0125) for x in X], mod=(),
        grilles=[([(-1, .300), (.60, .300), (.74, .420), (.62, .545), (-1, .560)], .018, (.334, .372, .410, .448, .486, .524), .0044, 14)], ouies=[([(.98, .290), (1.08, .300), (1.12, .430), (1.05, .430)], .010)], traits=[])
    Xr = np.arange(.66, 1.18, .098)
    ar = dict(feu=[(.54, .782), (1.26, .800), (1.24, .890), (.58, .872)], rf=.010, trait=[([(x, .808 + .020 * (x - .6)), (x + .003, .852 + .020 * (x - .6))], .0125) for x in Xr], bas=[(-1, .10), (1.40, .10), (1.40, .270), (1.0, .310), (.78, .420), (-1, .425)], rb=.03, cata=(.92, .345), decoupes=[([(-1, .200), (.54, .200), (.62, .300), (-1, .300)], .014, 7)], traits=[([(x, .206), (x, .294)], .006, 14) for x in (.16, .34)])
    arc = pc([(1.45, .88), (1.05, 1.12), (.62, 1.290), (.10, 1.358), (-.45, 1.350), (-.90, 1.285), (-1.25, 1.180), (-1.48, 1.060), (-1.62, .95)])
    return bicorps(4.12, 1.445, la=.24, ch=(.050, .132, .180), W=1.800, wb=2.590, fo=.850, yb=.165, wr=.330, rim=.246, tw=.220, recul=.290, bp=-.215, cot=1.86, bw=.18, nez=.840, capot=.945, cowl_y=1.000, ceint=(.950, .978, 1.062), pli=(.80, .05, .01), cf=.30, pf=2.2, cr=.20, prr=2.5, k_coin=.20, k_nez=.13, dome=.022, zd=.42,
        flanc=flanc(ye=.830, pe=.085, haut=.68, bas=.085, ail=(.044, .058), la=.19, creux=(.034, .43, .080), han=.040, jupe=.235), arc=arc, custode=(-2.0, .5), mt=((-1.085, .10),), hay=(.60, .62), poig=((-.070, .790), (-1.005, .850)), petales=dict(n=6, demi=30, base=.34, evase=.18, tourne=.12, jeu=.008), garde=.024, garni=.018, garnih=.95, lame=.222, plF=.365, plR=.690, av=av, ar=ar, ybas=.93,
        hab=hab(dict(SABLE=(.34, .35, .37), ANTH=(.060, .062, .068), CLAIR=CL), sol=.255, ar=(-.935, .350, .490), ya=.660))

def trocadero():
    """crossover urbain, segment B-SUV (référence de marché : Peugeot 2008)"""
    A = [(.72, .650), (.735, .700), (.80, .732), (.92, .744), (1.04, .736), (1.11, .708), (1.13, .660)]
    av = dict(phare=[(.68, .636), (1.165, .642), (1.165, .720), (1.07, .760), (.92, .768), (.78, .754), (.69, .714)], rp=.010, dans=1, drl=[(A, .0085)], mod=[(.800, .655, .095, .034, .01), (.955, .656, .095, .034, .01)],
        grilles=[([(-1, .470), (.54, .470), (.60, .560), (.56, .690), (-1, .700)], .016, (.506, .548, .590, .632, .672), .0085, 2), ([(-1, .275), (.72, .275), (.66, .360), (-1, .365)], .012, (.305, .335), .0048, 14)], ouies=[], traits=[])
    Ar = [(.76, .752), (.775, .820), (.86, .862), (1.00, .866), (1.09, .830), (1.11, .762)]
    ar = dict(noir=[(-1, .826), (.70, .826), (.70, .866), (-1, .866)], rn=.010, feu=[(.71, .735), (1.150, .742), (1.150, .840), (1.03, .894), (.84, .890), (.72, .835)], rf=.012, trait=[(Ar, .0100)], bas=[(-1, .10), (1.40, .10), (1.40, .355), (1.05, .370), (.88, .455), (-1, .455)], rb=.02, cata=(.95, .365), decoupes=[([(-1, .210), (.50, .210), (.58, .310), (-1, .310)], .012, 7)], traits=[])
    return bicorps(4.30, 1.560, la=.14, ch=(.024, .066, .098), W=1.800, wb=2.610, fo=.880, yb=.215, wr=.352, rim=.248, tw=.225, recul=.360, bp=-.225, cot=1.62, bw=.13, nez=.940, capot=1.060, cowl_y=1.110, ceint=(1.055, 1.070, 1.130), pli=(.88, .04, .01), cf=.22, pf=2.9, cr=.13, prr=3.2, k_coin=.12, k_coin_ar=.11, k_nez=.085, k_aile=.055, k_ep=.028, k_toit=.070, dome=.026, zd=.40,
        flanc=flanc(ye=.945, pe=.045, haut=.62, bas=.060, ail=(.042, .044), carre=4, creux=(.020, .50, .10), pli=(.780, .850, .014), han=.010, bdc=(.34, .38, .016), jupe=.285, jeu=.40), custode=(-1.355, .28), mt=((-1.170, .10),), hay=(.60, .62), poig=((-.085, .905), (-1.030, .935)), petales=dict(n=5, demi=36, base=.40, evase=.10, tourne=.08, jeu=.008), toitnoir=1, garde=.032, garni=.050, lame=.290, plF=.400, plR=.600, av=av, ar=ar, ybas=1.02,
        hab=hab(dict(SABLE=(.10, .15, .17), CUIR=(.10, .15, .17), ANTH=(.060, .062, .066), CLAIR=CL), planche='sport', sol=.330, ar=(-.945, .355, .495), ya=.745, volant=dict(lz=.174, ly=.150, e=2 / 2.6)))

def passy():
    """petite voiture haute et confortable (référence de marché : Citroën C3)"""
    P = lambda x, y, r=.050: [([(x - r, y), (x + r, y)], .0115), ([(x, y - r * .86), (x, y + r * .86)], .0115)]
    av = dict(phare=rect(.665, .590, 1.105, .738, .003), rp=.045, dans=1, drl=P(.785, .665) + P(.985, .667), mod=(), grilles=[([(-1, .300), (.58, .300), (.58, .420), (-1, .420)], .030, (.330, .360, .390), .0045, 14)], ouies=[(rect(.76, .305, .90, .415), .030)], traits=[([(-.1, .665), (.56, .665)], .0060, 8)])
    ar = dict(feu=rect(.665, .775, 1.095, .925, .003), rf=.045, trait=P(.785, .851) + P(.975, .853), bas=[(-1, .10), (1.40, .10), (1.40, .385), (-1, .385)], rb=.05, cata=(.78, .350), decoupes=[], traits=[])
    return bicorps(4.02, 1.570, la=.08, ch=(.016, .044, .068), W=1.770, wb=2.545, fo=.790, yb=.210, wr=.334, rim=.230, tw=.210, recul=.215, bp=-.190, cot=1.36, bw=.12, nez=.945, capot=1.055, cowl_y=1.100, ceint=(1.050, 1.056, 1.080), pli=(.88, .04, .01), cf=.24, pf=2.8, cr=.15, prr=3.0, k_coin=.18, k_coin_ar=.15, k_nez=.12, k_aile=.075, k_toit=.095, dome=.012,
        flanc=flanc(ye=.945, pe=.020, haut=.60, bas=.050, pav=.070, par=.060, ail=(.036, .036), la=.15, creux=(.012, .52, .11), han=.004, bdc=(.36, .40, .018), jupe=.285, jeu=.36), custode=(-1.330, .10), mt=((-1.120, .04),), hay=(.60, .60), poig=((-.055, .900), (-1.000, .905)), petales=dict(n=4, demi=45, base=.48, evase=.20, tourne=0, jeu=.012), toitnoir=1, garde=.030, garni=.040, lame=.285, plF=.500, plR=.560, av=av, ar=ar, ybas=1.02,
        hab=hab(dict(SABLE=(.44, .42, .39), CUIR=(.44, .42, .39), POUTRE=(.44, .42, .39), ANTH=(.085, .086, .090), CLAIR=CL), planche='tablette', console='accoudoir', sol=.320, ar=(-.935, .350, .490), ya=.740, volant=dict(lz=.178, ly=.150, e=2 / 2.5)))

def magma():
    """SUV coupé sportif V8 (référence de marché : Audi RSQ8)"""
    f = [(.56, .690), (.72, .712), (.80, .694), (.95, .728), (1.03, .706), (1.18, .742), (1.27, .722)]
    av = dict(phare=[(.50, .672), (.86, .676), (1.30, .700), (1.33, .752), (1.12, .764), (.62, .728)], rp=.005, dans=1, drl=[(f, .0072)], mod=(),
        grilles=[([(-1, .640), (.40, .640), (.45, .668), (.40, .692), (-1, .696)], .008, (.668,), .0055, 14), ([(-1, .255), (.56, .255), (.74, .330), (.66, .500), (.50, .545), (-1, .550)], .014, (.292, .332, .372, .412, .452, .492, .528), .0062, 14)], ouies=[([(.86, .262), (1.02, .275), (1.13, .520), (1.05, .555), (.90, .400)], .012)], traits=[([(.93, .310), (1.05, .490)], .0065, 14)])
    g = [(.05, .830), (.34, .836), (.44, .814), (.62, .846), (.74, .822), (.95, .856), (1.05, .830), (1.24, .862)]
    ar = dict(noir=[(-1, .796), (.80, .794), (1.31, .814), (1.29, .892), (.80, .872), (-1, .868)], rn=.010, feu=[(-1, .804), (.80, .802), (1.295, .822), (1.275, .883), (.80, .864), (-1, .860)], rf=.006, trait=[(g, .0082)], bas=[(-1, .10), (1.40, .10), (1.40, .310), (1.10, .335), (.92, .460), (-1, .485)], rb=.02, cata=(1.04, .385), decoupes=[([(-1, .195), (.50, .195), (.62, .390), (-1, .390)], .012, 7)], traits=[([(x, .202), (x, .382)], .0075, 14) for x in (.10, .23, .36)])
    L, H = 5.00, 1.680; xr = -L / 2; arc = pc([(1.30, 1.04), (.95, 1.34), (.55, 1.530), (.10, 1.592), (-.50, 1.580), (-1.05, 1.500), (-1.45, 1.380), (-1.76, 1.240), (-1.92, 1.10)])
    return commun(L=L, W=2.000, H=H, wb=3.000, fo=.930, yb=.215, wr=.402, rim=.305, tw=.300, recul=.440, bp=-.215, cot=1.80, bw=.17, nez=.955, capot=1.090, cowl_y=1.150, ceint=(1.090, 1.115, 1.185), pli=(.88, .05, .01), berline=1, malle=1.215, becquet=.026, k_malle=.050, nlun=-.35, cf=.26, pf=2.6, cr=.17, prr=2.8, k_coin=.15, k_coin_ar=.13, k_nez=.095, k_aile=.070, k_ep=.030, k_toit=.085, dome=.036, zd=.42,
        flanc=flanc(ye=.945, pe=.070, haut=.66, bas=.085, pav=.095, par=.085, ail=(.066, .078), la=.17, creux=(.040, .50, .095), pli=(.800, .900, .014), han=.046, bdc=(.34, .38, .016), jupe=.285), arc=arc, custode=(-2.3, .5), mt=((-1.235, .10),), hay=(.64, .64), poig=((-.075, .905), (-1.060, .950)),
        toitr=[(xr + 1.80, H - .014), (xr + 1.20, H - .080), (xr + .72, H - .180)], lun=[(1.02, .13), (1.20, .17), (1.27, .285), (1.37, .485), (1.455, .665), (1.483, .700), (1.500, .640), (1.68, .56)], kb=.62, bl=.13, lunette=(1.250, 1.440), aileron=(xr + .035, 1.192), pra=[(.10, .11), (.22, .050), (.32, .010), (.42, 0), (.55, .004), (.62, .020), (.70, .040), (.80, .040), (.90, .022), (1.00, .022), (1.10, .030)],
        petales=dict(n=5, demi=36, base=.30, evase=.10, tourne=.12, jeu=.006, sombre=1), garde=.034, garni=.036, lame=.290, plF=.420, plR=.640, av=av, ar=ar, ybas=1.00, finciel=1.00, pots=((.64, .300, .062, .048), (.79, .306, .062, .048)),
        hab=hab(dict(SABLE=(.36, .045, .030), CUIR=(.36, .045, .030), ANTH=(.040, .041, .045), CLAIR=(.42, .42, .41)), planche='sport', baquet=1, sol=.335, ar=(-1.020, .395, .535), av=(0, .390, .535), ya=.760, volant=dict(lz=.182, ly=.164, e=2 / 2.6)))

def ouragan():
    """grand break sportif V8 (référence de marché : Audi RS6 Avant)"""
    R = lambda i: [(.60 + i * .085, .708 - i * .0215), (1.20 + i * .030, .744 - i * .0275)]
    av = dict(phare=[(.52, .694), (.80, .640), (1.31, .672), (1.31, .756), (1.10, .762)], rp=.006, dans=1, drl=[(R(0), .0062), (R(1), .0062), (R(2), .0062)], mod=(),
        grilles=[([(-1, .225), (.60, .225), (.72, .290), (.62, .420), (-1, .430)], .014, (.262, .300, .338, .376, .408), .0058, 14), ([(-1, .648), (.34, .648), (.38, .670), (-1, .676)], .008, (), .004, 14)], ouies=[([(.84, .232), (1.02, .245), (1.12, .500), (1.04, .520), (.90, .390)], .012)], traits=[([(.92, .285), (1.04, .455)], .0065, 14)])
    Q = lambda i: [(.62 + i * .085, .862 - i * .022), (1.22 + i * .02, .900 - i * .030)]
    ar = dict(feu=[(.53, .846), (.80, .788), (1.31, .816), (1.29, .912), (1.10, .910)], rf=.006, trait=[(Q(0), .0075), (Q(1), .0075), (Q(2), .0075)], bas=[(-1, .10), (1.40, .10), (1.40, .285), (1.10, .310), (.92, .430), (-1, .450)], rb=.02, cata=(1.04, .360), decoupes=[([(-1, .180), (.46, .180), (.56, .350), (-1, .350)], .012, 7)], traits=[([(x, .186), (x, .343)], .0075, 14) for x in (.10, .22, .34)])
    return bicorps(5.00, 1.475, la=.24, ch=(.022, .066, .112), W=1.955, wb=2.930, fo=.930, yb=.155, wr=.368, rim=.284, tw=.290, recul=.420, bp=-.215, cot=1.92, bw=.17, nez=.830, capot=.945, cowl_y=1.005, ceint=(.950, .968, 1.020), pli=(.80, .05, .01), cf=.27, pf=2.5, cr=.17, prr=2.8, k_coin=.15, k_coin_ar=.13, k_nez=.095, k_aile=.070, k_ep=.030, k_toit=.085, dome=.030, zd=.42, tum=.40,
        flanc=flanc(ye=.825, pe=.055, haut=.68, bas=.085, pav=.095, par=.080, ail=(.070, .080), la=.16, creux=(.044, .42, .090), pli=(.690, .770, .012), han=.040, jupe=.225), custode=(-1.930, .72), mt=((-1.215, .10), (-1.330, .16)), hay=(.64, .62), poig=((-.075, .790), (-1.060, .825)), petales=dict(n=6, demi=30, base=.26, evase=.12, tourne=.10, jeu=.005, sombre=1), garde=.022, garni=None, lame=.205, plF=.400, plR=.690, av=av, ar=ar, ybas=.93, barres=(-.10, -1.85), barresnoires=1, pots=((.62, .262, .066, .050),),
        hab=hab(dict(SABLE=(.050, .051, .055), CUIR=(.16, .19, .24), ANTH=(.040, .041, .045), CLAIR=(.42, .42, .41)), planche='sport', baquet=1, sol=.240, ar=(-1.010, .390, .530), av=(0, .385, .530), ya=.645, volant=dict(lz=.180, ly=.160, e=2 / 2.6)))

PARC = dict(rivoli=rivoli, auteuil=auteuil, republique=republique, madeleine=madeleine, trocadero=trocadero, passy=passy, magma=magma, ouragan=ouragan); M.MODELES.update(PARC)
def feux(sortie, noms):
    import json; j = json.load(open(sortie))
    for n in noms: j[n] = M.construire(dict(PARC[n](), feux_seuls=1), 1, False)
    json.dump(j, open(sortie, 'w'), separators=(',', ':'))
if __name__ == '__main__' and sys.argv[1] == 'feux': feux(sys.argv[2], list(PARC) if len(sys.argv) < 4 else sys.argv[3].split(','))
def produire(o, noms, lv='0', interieur=True):
    import os, json; os.makedirs(o, exist_ok=True)
    for n in noms:
        S = M.make(n, o, lv)
        if '0' in lv and interieur: import habitacle; R = habitacle.exporter(M.volume(dict(PARC[n](), dw=S['hw'] - PARC[n]()['W'] / 2)), S, f'{o}/{n}_int.glb'); json.dump(R, open(f'{o}/{n}.json', 'w'))
if __name__ == '__main__' and sys.argv[1] != 'feux': produire(sys.argv[1], list(PARC) if sys.argv[2] == 'all' else sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else '0', 'sansint' not in sys.argv)

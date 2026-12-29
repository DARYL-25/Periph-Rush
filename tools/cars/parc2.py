# Parc français (v65), deuxième et troisième vagues : SUV et compactes du classement des ventes, puis modèles plus anciens encore nombreux sur les routes.
# Proportions calculées par auto() ; dessin, signature lumineuse, jantes et habitacle propres au jeu ; aucun logo, aucun modèle copié.
import sys
import numpy as np, moderne as M, parc as P1
from parc import *
from parc import bicorps, hab, CL, NOIR_
from moderne import pc
cap = lambda x, y, r: ([(x - .002, y), (x + .002, y)], r)                       # optique ronde
def auto(L, W, H, wb, fo, yb=.165, fl=None, h=None, dl=0, **k):
    """gabarit complet déduit de la hauteur (d) et de la garde au sol ; tout reste modifiable par k"""
    d = .92 * (min(H, 1.56) - 1.44) + .45 * max(0, H - 1.56) + dl; g = yb - .165; a1 = L / 2 - fo - wb; suv = yb > .185; pal = k.pop('pal'); la = k.pop('la', .14)
    f = dict(ye=.845 + .9 * d, pe=.055, haut=.67, bas=.070, ail=(.036, .042), creux=(.020, .42 + .7 * d, .085), han=.016, jupe=.235 + g); f.update(dict(bdc=(.34, .38, .016), jeu=.40) if suv else {}); f.update(fl or {})
    D = dict(W=W, wb=wb, fo=fo, yb=yb, recul=.30, bp=-.21, cot=1.70, bw=.15, nez=.840 + .92 * d, capot=.945 + .97 * d, cowl_y=1.000 + .97 * d, ceint=(.952 + .95 * d, .970 + .95 * d, 1.035 + .92 * d), pli=(.80 + .73 * d, .045, .01), cf=.25, pf=2.6, cr=.16, prr=2.8, k_coin=.16, k_nez=.11, dome=.018, custode=(a1 - .01, .40), mt=((a1 + .20, .10),), hay=(.60, .62), poig=((-.07, .80 + .95 * d), (a1 + .35, .845 + .80 * d)),
        garde=.030 if suv else .026, garni=.045 if suv else None, garnih=.95, lame=.225 + 1.3 * g, plF=.40 + .5 * g, plR=.690 + .75 * d, ybas=.93 + .8 * d)
    D.update(k); D['hab'] = hab(pal, **dict(dict(sol=.255 + 1.5 * g, ar=(a1 + .42, .195 * W, .272 * W), av=(0, .198 * W, .281 * W), ya=.66 + .75 * d), **(h or {})))
    return bicorps(L, H, la=la, flanc=flanc(**f), **D)
a_ = lambda L, fo, wb: L / 2 - fo - wb
AR = lambda feu, trait, bas=.37, rf=.010, dec=1, **k: dict(dict(feu=feu, rf=rf, trait=trait, bas=[(-1, .10), (1.40, .10), (1.40, bas - .10), (1.05, bas - .07), (.80, bas), (-1, bas)], rb=.03, cata=(.90, bas - .035), decoupes=[([(-1, .200), (.48, .200), (.56, .290), (-1, .290)], .014, 7)] if dec else [], traits=[]), **k)
BAS = lambda x, y0, y1, n=3, r=.014, z=14: ([(-1, y0), (x, y0), (x + .10, (y0 + y1) / 2), (x - .04, y1), (-1, y1)], r, tuple(np.linspace(y0, y1, n + 2)[1:-1]), .0046, z)
PAL = lambda s, a=(.060, .062, .066), c=None: dict(SABLE=s, CUIR=c or s, ANTH=a, CLAIR=CL)

def etoile():
    """SUV compact à la chute de toit fuyante (référence de marché : Peugeot 3008)"""
    E = lambda x, y, s, l: [([(x + .10 * np.cos(t) * l * .4, y + .10 * np.sin(t) * l * .30), (x + l * .235 * np.cos(t), y + l * .115 * np.sin(t))], s) for t in (-.42, -.05, .32, .75)]
    av = dict(phare=[(.62, .650), (1.24, .650), (1.27, .755), (1.02, .772), (.62, .706)], rp=.008, dans=1, drl=E(.70, .682, .0080, 2.1), mod=(), grilles=[([(-1, .455), (.46, .455), (.56, .560), (.44, .672), (-1, .680)], .02, (.492, .530, .568, .606, .644), .0052, 14), BAS(.60, .270, .350, 1)], ouies=[([(.88, .290), (1.03, .300), (1.08, .420), (1.00, .420)], .010)], traits=[])
    ar = AR([(.60, .792), (1.25, .772), (1.24, .902), (.98, .914), (.60, .866)], E(.68, .830, .0100, 2.0), .45)
    L, H = 4.54, 1.640; arc = pc([(1.50, .98), (1.05, 1.27), (.62, 1.465), (.10, 1.545), (-.50, 1.535), (-1.00, 1.450), (-1.38, 1.325), (-1.62, 1.200), (-1.75, 1.08)])
    return auto(L, 1.895, H, 2.740, .915, .215, la=.27, ch=(.060, .150, .205), wr=.366, rim=.262, tw=.235, recul=.35, bp=-.20, cot=1.80, arc=arc, custode=(-2.2, .5), k_coin=.14, k_nez=.10, k_ep=.030, k_aile=.060, zd=.42, dome=.024, fl=dict(pe=.070, han=.036, ail=(.046, .054), creux=(.030, .50, .095), pli=(.800, .880, .013)), petales=dict(n=5, demi=36, base=.34, evase=.20, tourne=.16, jeu=.007), toitnoir=1, av=av, ar=ar, pal=PAL((.30, .32, .35), c=(.16, .22, .30)), h=dict(planche='sport', volant=dict(lz=.174, ly=.150, e=2 / 2.6)))
def gambetta():
    """petit SUV hybride musclé (référence de marché : Toyota Yaris Cross)"""
    S_ = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x + 2 * w, y + h), (x + 2 * w, y + 2 * h), (x + 3 * w, y + 2 * h)]
    av = dict(phare=[(.58, .640), (1.12, .654), (1.25, .690), (1.25, .772), (1.00, .766), (.58, .702)], rp=.012, dans=1, drl=[(S_(.64, .668, .180, .036), .0085)], mod=[(.99, .676, .075, .024, .06), (1.085, .682, .075, .024, .08)],
        grilles=[([(-1, .640), (.46, .640), (.46, .672), (-1, .678)], .010, (), .004, 14), ([(-1, .285), (.60, .285), (.52, .520), (-1, .530)], .03, (.325, .365, .405, .445, .485), .0052, 14)], ouies=[([(.80, .300), (.97, .300), (1.05, .470), (.94, .470)], .016)], traits=[])
    ar = AR([(.62, .770), (1.20, .784), (1.20, .902), (.94, .902), (.62, .846)], [(S_(.67, .806, .155, .032), .0110)], .47)
    return auto(4.18, 1.765, 1.595, 2.560, .860, .205, la=.12, ch=(.028, .072, .108), wr=.348, rim=.240, tw=.215, recul=.30, cot=1.62, k_coin=.18, zd=.38, fl=dict(carre=5, ail=(.050, .056), pe=.070, creux=(.028, .50, .10)), petales=dict(n=5, demi=36, base=.44, evase=.06, tourne=0, jeu=.012), av=av, ar=ar, pal=PAL((.14, .145, .155)), h=dict(planche='robuste', console='accoudoir'))
def jasmin():
    """petite citadine hybride ramassée (référence de marché : Toyota Yaris)"""
    y = lambda x: .690 + .055 * (x - .6)
    av = dict(phare=[(.54, .652), (.90, .656), (1.24, .694), (1.27, .764), (.98, .762), (.60, .724)], rp=.020, dans=1, drl=[cap(x, y(x), .0165) for x in np.arange(.64, 1.20, .098)], mod=(), grilles=[([(-1, .270), (.72, .270), (.56, .500), (-1, .530)], .04, (.310, .350, .390, .430, .470), .0046, 14)], ouies=[], traits=[])
    ar = AR([(.56, .800), (1.20, .800), (1.25, .872), (1.04, .912), (.62, .872)], [cap(x, .838 + .03 * (x - .6), .0205) for x in np.arange(.66, 1.18, .100)], .39, rf=.022)
    return auto(3.94, 1.745, 1.500, 2.560, .770, .160, la=.12, ch=(.030, .078, .115), wr=.318, rim=.226, tw=.205, recul=.17, bp=-.15, cot=1.60, bw=.18, cf=.31, pf=2.3, cr=.21, prr=2.5, k_coin=.22, k_nez=.15, dl=-.025, fl=dict(pe=.090, han=.034, ail=(.038, .058), creux=(.026, .42, .080)), petales=dict(n=8, demi=22.5, base=.40, evase=.18, tourne=0, jeu=.007), av=av, ar=ar, pal=PAL((.33, .34, .36)), h=dict(planche='planche', console='accoudoir'))
def nation():
    """familiale électrique aux flancs tendus (référence de marché : Renault Scénic E-Tech)"""
    A = lambda x, y, s, h=.040: ([(x + s * .034 * np.cos(t), y + h * np.sin(t)) for t in np.linspace(-1.35, 1.35, 9)], .0088)
    av = dict(phare=[(.70, .628), (1.18, .640), (1.21, .742), (.76, .730)], rp=.014, dans=1, drl=[A(.850, .681, -1), A(.930, .683, 1), A(1.075, .688, -1)], mod=(), grilles=[BAS(.70, .265, .360, 2)], ouies=[([(.96, .290), (1.07, .300), (1.12, .470), (1.05, .470)], .010)], traits=[([(-.1, .690), (.60, .690)], .0045, 8)])
    ar = AR([(.72, .782), (1.20, .792), (1.18, .896), (.76, .888)], [A(.850, .838, -1), A(.930, .839, 1), A(1.070, .842, -1)], .42, noir=[(-1, .815), (.73, .815), (.75, .858), (-1, .858)], rn=.008)
    return auto(4.47, 1.864, 1.575, 2.785, .845, .185, la=.16, ch=(.030, .080, .118), wr=.366, rim=.272, tw=.235, recul=.24, bp=-.16, cot=1.86, bw=.17, k_coin=.18, k_nez=.12, zd=.42, dl=-.01, fl=dict(pe=.050, ail=(.040, .046), creux=(.030, .47, .085), pli=(.760, .800, .012)), petales=dict(n=6, demi=30, base=.46, evase=.05, tourne=.22, jeu=.006), toitnoir=1, garni=.030, garde=.026, av=av, ar=ar, pal=PAL((.42, .43, .45)), h=dict(planche='planche', console='accoudoir'))
def vincennes():
    """SUV simple et baroudeur (référence de marché : Dacia Duster)"""
    H_ = lambda x, y, w, h, e: [([(x, y - h), (x, y + h)], e), ([(x + w, y - h), (x + w, y + h)], e), ([(x, y), (x + w, y)], e)]
    av = dict(noir=rect(-1, .598, 1.14, .736, .004), rn=.012, phare=rect(.70, .608, 1.13, .726, .003), rp=.012, dans=1, drl=H_(.765, .668, .300, .036, .0105), mod=[(.835, .686, .16, .020, 0)], grilles=[(rect(-1, .612, .655, .722), .010, (.648, .686), .0060, 2), (rect(-1, .290, .74, .410), .024, (.330, .370), .0058, 14)], ouies=[(rect(.86, .320, 1.02, .410), .024)], traits=[])
    ar = AR(rect(.76, .740, 1.14, .905, .003), H_(.825, .824, .250, .052, .0120), .42, rf=.014, dec=0)
    return auto(4.34, 1.813, 1.660, 2.657, .850, .235, la=.09, ch=(.014, .040, .064), wr=.362, rim=.236, tw=.225, recul=.32, bp=-.21, cot=1.42, bw=.10, cf=.20, pf=3.0, cr=.12, prr=3.4, k_coin=.13, k_coin_ar=.11, k_nez=.085, k_aile=.050, k_ep=.026, k_toit=.070, dome=.030, zd=.40, custode=(-1.350, .16), fl=dict(carre=5, pe=.030, haut=.60, ail=(.052, .052), creux=(.018, .54, .11), bdc=(.40, .44, .022), jeu=.38), affleur=None, retro=('det', NOIR_), petales=dict(n=6, demi=30, base=.52, evase=.10, tourne=0, jeu=.012), garni=.066, barres=(-.05, -1.55), barresnoires=1, av=av, ar=ar, pal=PAL((.22, .23, .19)), h=dict(planche='robuste', console='console'))
def odeon():
    """petit SUV urbain aux formes rondes (référence de marché : Renault Captur)"""
    A = lambda x, y, r, e: ([(x + r * 1.65 * np.cos(t), y + r * np.sin(t)) for t in np.linspace(.12, 3.02, 13)], e)
    av = dict(phare=[(.62, .632), (1.17, .646), (1.21, .706), (1.12, .764), (.76, .752), (.62, .692)], rp=.022, dans=1, drl=[A(.905, .656, r, .0068) for r in (.030, .056, .082)], mod=(), grilles=[([(-1, .590), (.46, .592), (.50, .640), (-1, .650)], .016, (.620,), .0045, 14), BAS(.62, .285, .420, 3, .02)], ouies=[], traits=[([(.86, .320), (1.06, .420)], .0060, 14)])
    ar = AR([(.62, .776), (1.17, .782), (1.20, .850), (1.08, .912), (.74, .904), (.62, .840)], [A(.895, .797, r, .0085) for r in (.030, .058, .086)], .43, rf=.022)
    return auto(4.24, 1.797, 1.576, 2.639, .840, .205, la=.13, ch=(.030, .080, .118), wr=.352, rim=.252, tw=.220, recul=.27, bp=-.20, cot=1.66, bw=.17, cf=.29, pf=2.3, cr=.20, prr=2.5, k_coin=.20, k_nez=.13, fl=dict(pe=.060, han=.028, ail=(.040, .050), creux=(.028, .48, .090)), petales=dict(n=10, demi=18, base=.36, evase=.24, tourne=.10, jeu=.006), toitnoir=1, av=av, ar=ar, pal=PAL((.24, .235, .23), c=(.42, .30, .18)), h=dict(planche='tablette', console='accoudoir', volant=dict(lz=.176, ly=.162)))
def voltaire():
    """compacte 5 portes au long capot (référence de marché : Peugeot 308)"""
    V = lambda x, y, w, h: [(x, y + h), (x + w * .42, y), (x + w, y + h * 1.25)]
    av = dict(phare=[(.52, .688), (.80, .644), (1.05, .654), (1.31, .752), (.98, .738), (.60, .724)], rp=.006, dans=1, drl=[(V(.62, .668, .58, .038), .0076)], mod=[(.78, .694, .070, .017, .06), (.87, .699, .070, .017, .08)], grilles=[([(-1, .330), (.44, .330), (.58, .470), (.44, .628), (-1, .642)], .014, (.370, .410, .450, .490, .530, .570, .606), .0048, 14), BAS(.62, .245, .305, 1, .01)], ouies=[([(.90, .270), (1.04, .282), (1.12, .440), (1.05, .450)], .010)], traits=[])
    ar = AR([(.54, .872), (.80, .800), (1.06, .806), (1.30, .892), (.96, .900)], [(V(.62, .826, .56, .040), .0095)], .40, rf=.007)
    return auto(4.367, 1.852, 1.441, 2.675, .870, .155, la=.16, ch=(.034, .086, .126), wr=.340, rim=.258, tw=.230, recul=.38, bp=-.24, cot=1.86, k_coin=.15, k_nez=.10, k_ep=.028, dome=.024, zd=.42, fl=dict(pe=.065, ail=(.040, .048), creux=(.026, .42, .080), pli=(.690, .800, .014), han=.028), petales=dict(n=5, demi=36, base=.30, evase=.26, tourne=.10, jeu=.007), av=av, ar=ar, pal=PAL((.09, .095, .11), c=(.10, .20, .24)), h=dict(planche='sport', volant=dict(lz=.172, ly=.146, e=2 / 2.7)))
def opera():
    """SUV familial hybride posé (référence de marché : Renault Symbioz)"""
    O = lambda y, a, x0=.62, x1=1.18: [(x, y + .035 * (x - .6) + a * np.sin((x - x0) / (x1 - x0) * 4 * np.pi)) for x in np.linspace(x0, x1, 33)]
    av = dict(phare=[(.56, .652), (1.23, .664), (1.25, .752), (.58, .728)], rp=.026, dans=1, drl=[(O(.692, .017), .0074)], mod=(), grilles=[([(-1, .612), (.42, .614), (.46, .652), (-1, .664)], .014, (.638,), .0045, 14), BAS(.66, .275, .385, 3)], ouies=[([(.92, .300), (1.04, .310), (1.08, .430), (1.00, .430)], .014)], traits=[])
    ar = AR([(.58, .792), (1.21, .800), (1.20, .890), (.60, .874)], [(O(.832, .018, .64, 1.16), .0095)], .43, rf=.024)
    return auto(4.413, 1.797, 1.575, 2.638, .880, .190, la=.15, ch=(.026, .070, .104), wr=.352, rim=.256, tw=.220, recul=.31, bp=-.20, cot=1.70, k_coin=.18, k_nez=.12, fl=dict(pe=.048, ail=(.036, .042), creux=(.026, .48, .095), pli=(.770, .830, .012)), petales=dict(n=7, demi=25.7, base=.40, evase=.14, tourne=.14, jeu=.007), barres=(-.10, -1.60), av=av, ar=ar, pal=PAL((.36, .34, .31)), h=dict(planche='planche'))
def daumesnil():
    """SUV familial haut et simple (référence de marché : Citroën C3 Aircross)"""
    C_ = lambda x, y, w, h, e: ([(x + w * .55, y - h), (x, y - h), (x, y + h), (x + w, y + h), (x + w, y - h * .1)], e)
    av = dict(phare=rect(.66, .600, 1.14, .742, .003), rp=.018, dans=1, drl=[C_(.715, .671, .150, .042, .0090), C_(.935, .673, .150, .042, .0090)], mod=(), grilles=[(rect(-1, .290, .66, .440), .020, (.327, .365, .403), .0055, 14)], ouies=[(rect(.82, .310, .96, .440), .020)], traits=[([(-.1, .705), (.60, .705)], .0050, 14), ([(-.1, .640), (.60, .640)], .0050, 14)])
    ar = AR(rect(.68, .765, 1.12, .915, .003), [C_(.735, .840, .130, .043, .0110), C_(.935, .842, .130, .043, .0110)], .42, rf=.018, dec=0)
    return auto(4.395, 1.795, 1.660, 2.670, .845, .215, la=.08, ch=(.012, .036, .060), wr=.350, rim=.242, tw=.215, recul=.26, bp=-.20, cot=1.40, bw=.11, cf=.21, pf=2.9, cr=.12, prr=3.3, k_coin=.14, k_coin_ar=.12, k_nez=.10, k_toit=.080, dome=.014, custode=(-1.52, .10), mt=((a_(4.395, .845, 2.670) + .16, .04),), fl=dict(pe=.022, haut=.60, ail=(.038, .038), carre=4, creux=(.014, .53, .11), bdc=(.38, .42, .018)), petales=dict(n=8, demi=22.5, base=.50, evase=.08, tourne=0, jeu=.009), garni=.050, barres=(.00, -1.70), barresnoires=1, av=av, ar=ar, pal=PAL((.40, .37, .33), (.085, .086, .090)), h=dict(planche='tablette', console='accoudoir'))
def invalides():
    """grand SUV familial confortable (référence de marché : Citroën C5 Aircross)"""
    B_ = lambda x0, y0, n, p, h0, dh, e: [([(x0 + i * p, y0), (x0 + i * p, y0 + h0 + i * dh)], e) for i in range(n)]
    av = dict(phare=[(.62, .618), (1.20, .626), (1.22, .776), (1.02, .764), (.62, .690)], rp=.010, dans=1, drl=B_(.675, .640, 5, .118, .022, .0195, .0110), mod=(), grilles=[([(-1, .560), (.52, .560), (.56, .612), (-1, .618)], .012, (.588,), .0050, 14), BAS(.70, .280, .430, 3)], ouies=[([(.92, .300), (1.05, .306), (1.09, .470), (1.00, .470)], .012)], traits=[])
    ar = AR([(.62, .760), (1.19, .768), (1.20, .926), (1.00, .912), (.62, .838)], B_(.675, .784, 5, .112, .022, .0200, .0130), .45, rf=.010)
    return auto(4.652, 1.902, 1.690, 2.784, .925, .215, la=.12, ch=(.020, .056, .088), wr=.372, rim=.264, tw=.235, recul=.34, bp=-.19, cot=1.66, bw=.15, k_coin=.17, k_coin_ar=.14, k_nez=.115, k_toit=.095, dome=.020, zd=.42, fl=dict(pe=.040, ail=(.044, .048), creux=(.028, .53, .10), bdc=(.36, .40, .018)), petales=dict(n=5, demi=36, base=.48, evase=.12, tourne=.18, jeu=.009), barres=(-.05, -1.75), av=av, ar=ar, pal=PAL((.30, .24, .19), c=(.30, .19, .12)), h=dict(planche='tablette', console='console'))
def alesia():
    """citadine sage et précise (référence de marché : Volkswagen Polo)"""
    y = lambda x: .690 + .030 * (x - .6)
    av = dict(phare=[(.56, .660), (1.16, .664), (1.25, .690), (1.25, .748), (.56, .722)], rp=.008, dans=1, drl=[([(.60, y(.60) + .010), (.90, y(.90) + .010)], .0080), ([(.985, y(.985) + .010), (1.035, y(1.035) + .010)], .0080), ([(1.12, y(1.12) + .010), (1.205, y(1.205) + .010)], .0080)], mod=[(.66, .668, .080, .017, .02), (.76, .671, .080, .017, .02)], grilles=[(rect(-1, .672, .53, .716), .008, (.694,), .0050, 14), BAS(.66, .270, .395, 3, .010)], ouies=[], traits=[([(.86, .300), (1.04, .300)], .0055, 14)])
    ar = AR([(.64, .782), (1.18, .794), (1.22, .888), (.68, .888)], [([(.72, .858), (.92, .861)], .0100), ([(.985, .862), (1.015, .862)], .0100), ([(1.085, .863), (1.155, .864)], .0100), ([(.74, .815), (1.14, .823)], .0070)], .37, rf=.012)
    return auto(4.074, 1.751, 1.451, 2.564, .800, .160, la=.12, ch=(.022, .060, .092), wr=.324, rim=.230, tw=.210, recul=.29, bp=-.21, cot=1.66, k_coin=.15, k_nez=.105, k_toit=.080, fl=dict(pe=.050, ail=(.030, .034), creux=(.016, .42, .085), pli=(.740, .800, .014), han=.012), petales=dict(n=5, demi=36, base=.42, evase=.24, tourne=0, jeu=.014), av=av, ar=ar, pal=PAL((.18, .19, .205)), h=dict(planche='planche'))

# ——— modèles plus anciens : optiques rondes à halogène, feux rouges pleins, instruments à l'ancienne ———
AN = dict(planche='ancienne', console='console', volant=dict(lz=.182, ly=.182, e=1.0)); ROND = lambda x, y, r=.026: cap(x, y, r)
def menilmontant():
    """citadine des années 2000 au long museau (référence de marché : Peugeot 206 et 207)"""
    av = dict(phare=[(.50, .664), (.66, .622), (.98, .656), (1.30, .772), (1.24, .784), (.90, .752), (.60, .708)], rp=.014, dans=1, reflet=1, drl=[ROND(.70, .674), ROND(.86, .694), ROND(1.02, .720, .015)], mod=(), grilles=[([(-1, .330), (.42, .330), (.58, .400), (.42, .500), (-1, .515)], .045, (.370, .412, .454), .0055, 14)], ouies=[], traits=[])
    ar = AR([(.80, .750), (1.12, .764), (1.18, .860), (1.12, .960), (.92, .930), (.82, .850)], [], .30, plein=1, sombre=[([(.80, .846), (1.25, .862)], .006)], rf=.030, dec=0)
    return auto(4.00, 1.735, 1.470, 2.530, .810, .160, la=.10, ch=(.030, .084, .125), wr=.306, rim=.200, tw=.190, recul=.24, bp=-.20, cot=1.74, bw=.20, cf=.36, pf=2.1, cr=.23, prr=2.4, k_coin=.24, k_nez=.17, k_ep=.050, k_aile=.10, k_toit=.10, dome=.008, dl=-.02, fl=dict(pe=.060, haut=.72, ail=(.030, .036), creux=(.012, .42, .09), han=.018), affleur=None, petales=dict(n=6, demi=30, base=.50, evase=.18, tourne=0, jeu=.010), av=av, ar=ar, pal=PAL((.14, .15, .17), (.075, .076, .080)), h=AN)
def convention():
    """citadine des années 2000-2015 toute en rondeurs (référence de marché : Renault Clio II à IV)"""
    av = dict(phare=[(.60, .640), (.86, .632), (1.18, .690), (1.24, .772), (1.00, .772), (.68, .716)], rp=.030, dans=1, reflet=1, drl=[ROND(.78, .678, .028), ROND(.98, .706, .028)], mod=(), grilles=[([(-1, .600), (.36, .604), (.40, .640), (-1, .648)], .016, (), .004, 14), ([(-1, .290), (.62, .290), (.56, .400), (-1, .410)], .030, (.330, .368), .0055, 14)], ouies=[], traits=[])
    ar = AR([(.80, .756), (1.10, .752), (1.20, .820), (1.16, .915), (.90, .905), (.80, .840)], [], .30, plein=1, sombre=[([(.78, .822), (1.25, .836)], .006)], rf=.034, dec=0)
    return auto(3.98, 1.710, 1.480, 2.575, .790, .160, la=.10, ch=(.024, .066, .102), wr=.304, rim=.196, tw=.190, recul=.23, bp=-.19, cot=1.60, bw=.19, cf=.33, pf=2.2, cr=.21, prr=2.5, k_coin=.24, k_nez=.17, k_ep=.050, k_aile=.10, k_toit=.10, dome=.006, dl=-.01, fl=dict(pe=.045, haut=.70, ail=(.028, .032), creux=(.010, .44, .09)), affleur=None, retro=('det', NOIR_), petales=dict(n=7, demi=25.7, base=.52, evase=.10, tourne=0, jeu=.010), av=av, ar=ar, pal=PAL((.17, .18, .20), (.085, .086, .090)), h=AN)
def abbesses():
    """petite citadine bulle des années 2000 (référence de marché : Citroën C3 première génération)"""
    av = dict(phare=[(.66, .600), (.94, .610), (1.14, .690), (1.14, .790), (.98, .800), (.74, .730)], rp=.050, dans=1, reflet=1, drl=[ROND(.84, .668, .030), ROND(1.00, .728, .028)], mod=(), grilles=[([(-1, .350), (.50, .350), (.56, .420), (.46, .480), (-1, .480)], .045, (.392, .436), .0060, 14)], ouies=[], traits=[])
    ar = AR([(.84, .740), (1.06, .744), (1.12, .840), (1.06, .950), (.92, .950), (.84, .860)], [], .32, plein=1, sombre=[([(.80, .846), (1.2, .846)], .006)], rf=.040, dec=0)
    L, H = 3.85, 1.520; arc = pc([(1.45, .93), (1.05, 1.20), (.60, 1.385), (.10, 1.452), (-.45, 1.440), (-.90, 1.355), (-1.22, 1.230), (-1.42, 1.090), (-1.55, .96)])
    return auto(L, 1.670, H, 2.460, .745, .170, la=.17, ch=(.050, .130, .185), wr=.300, rim=.190, tw=.180, recul=.10, bp=-.13, cot=1.60, bw=.22, arc=arc, custode=(-2.0, .5), cf=.38, pf=2.0, cr=.26, prr=2.2, k_coin=.28, k_coin_ar=.24, k_nez=.20, k_ep=.055, k_aile=.12, k_toit=.13, dome=.004, dl=-.03, fl=dict(pe=.040, haut=.70, ail=(.030, .034), creux=(.008, .46, .10)), affleur=None, petales=dict(n=5, demi=36, base=.56, evase=.06, tourne=0, jeu=.014), av=av, ar=ar, pal=PAL((.26, .28, .31), (.10, .10, .105)), h=AN)
def bercy():
    """mini-citadine monocorps trois portes des années 1990 (référence de marché : Renault Twingo première génération)"""
    L, H = 3.43, 1.425; xr = -L / 2; dm = lambda x, y, r: [(x + r * 1.5 * np.cos(t), y - r * .45 + r * 1.45 * max(0, np.sin(t)) ** .8) for t in np.linspace(0, np.pi, 11)]
    av = dict(phare=dm(.80, .670, .100), rp=.020, dans=1, reflet=1, drl=[ROND(.80, .668, .034)], mod=(), grilles=[(rect(-1, .490, .44, .550), .028, (.520,), .0055, 14)], ouies=[], traits=[])
    ar = AR(rect(.80, .640, 1.02, .820, .003), [], .34, plein=1, sombre=[([(.78, .738), (1.1, .738)], .006)], rf=.040, dec=0)
    arc = pc([(1.30, .88), (1.00, 1.09), (.55, 1.285), (.05, 1.350), (-.50, 1.345), (-.90, 1.300), (-1.15, 1.225), (-1.33, 1.110), (-1.45, .95)])
    return commun(L=L, W=1.630, H=H, wb=2.345, fo=.575, yb=.180, wr=.282, rim=.178, tw=.165, recul=-.035, bp=-.340, cot=1.50, bw=.18, nez=.800, capot=.880, cowl_y=.920, ceint=(.885, .892, .905), pli=(.75, .02, .01), portes=2,
        cf=.23, pf=2.4, cr=.17, prr=2.6, k_coin=.15, k_coin_ar=.15, k_nez=.12, k_aile=.09, k_toit=.12, k_mont=.08, k_lun=.08, dome=.004, zd=.42, tum=.28, gar=.09, flanc=flanc(ye=.78, pe=.02, haut=.64, ail=(.024, .026), la=.15, creux=(.006, .46, .10), han=.004, jupe=.250, jeu=.32), arc=arc, custode=(-1.9, .5), mt=(), hay=(.56, .555), poig=((-.170, .755),), affleur=None, retro=('det', NOIR_),
        petales=dict(n=6, demi=30, base=.58, evase=.02, tourne=0, jeu=.012), toitr=[(xr + 1.00, H - .014), (xr + .50, H - .058), (xr + .17, H - .125)], lun=[(.64, .030), (.860, .055), (.93, .085), (1.225, .215), (1.268, .205), (1.292, .130), (H, .12)], kb=.80, bl=.10, lunette=(.940, 1.245), aileron=(xr + .205, 1.270),
        pra=[(.10, .13), (.22, .065), (.32, .016), (.42, 0), (.56, .002), (.68, .010), (.80, .024), (.90, .040), (1.05, .075)], garde=.024, garni=None, lame=.240, plF=.405, plR=.560, hab=hab(PAL((.20, .27, .36), (.10, .10, .105)), sol=.275, ar=(-.830, .300, .420), av=(0, .315, .450), ya=.625, **AN), av=av, ar=ar, ybas=.86, finciel=.36)
def monceau():
    """compacte sérieuse des années 2010 (référence de marché : Volkswagen Golf)"""
    av = dict(phare=[(.62, .650), (1.12, .654), (1.21, .690), (1.20, .762), (.66, .734)], rp=.018, dans=1, reflet=1, drl=[ROND(.78, .692, .026), ROND(.96, .699, .026)], mod=(), grilles=[(rect(-1, .662, .58, .712), .010, (.687,), .0055, 14), (rect(-1, .285, .52, .395), .016, (.322, .358), .0055, 14)], ouies=[(rect(.80, .300, .94, .375), .030)], traits=[])
    ar = AR([(.70, .770), (1.16, .778), (1.20, .860), (1.12, .895), (.72, .892)], [], .30, plein=1, sombre=[([(.68, .826), (1.25, .832)], .006), ([(.98, .76), (.98, .826)], .006)], rf=.022, dec=0)
    return auto(4.230, 1.788, 1.465, 2.620, .830, .155, la=.12, ch=(.020, .054, .084), wr=.318, rim=.222, tw=.205, recul=.31, bp=-.21, cot=1.60, cf=.25, pf=2.5, cr=.16, prr=2.8, k_coin=.18, k_nez=.13, k_toit=.085, dome=.010, fl=dict(pe=.030, ail=(.026, .028), creux=(.010, .42, .09), pli=(.750, .780, .012), han=.008), custode=(-1.27, .62), affleur=None, petales=dict(n=5, demi=36, base=.46, evase=.16, tourne=0, jeu=.014), av=av, ar=ar, pal=PAL((.12, .125, .135), (.055, .056, .060)), h=AN)
def chatelet():
    """compacte familiale des années 2010 (référence de marché : Renault Mégane III)"""
    av = dict(phare=[(.52, .690), (.74, .640), (1.02, .648), (1.28, .750), (1.26, .782), (.90, .752)], rp=.016, dans=1, reflet=1, drl=[ROND(.80, .686, .026), ROND(.97, .702, .026)], mod=(), grilles=[([(-1, .625), (.40, .635), (.44, .660), (-1, .664)], .010, (), .004, 14), ([(-1, .275), (.62, .275), (.72, .330), (.58, .440), (-1, .460)], .030, (.312, .350, .388, .424), .0050, 14)], ouies=[([(.88, .290), (1.04, .306), (1.06, .390), (.96, .390)], .020)], traits=[])
    ar = AR([(.66, .802), (.98, .770), (1.24, .846), (1.22, .912), (.92, .910)], [], .32, plein=1, sombre=[([(.78, .838), (1.25, .872)], .006)], rf=.016, dec=0)
    return auto(4.300, 1.808, 1.471, 2.645, .870, .155, la=.15, ch=(.036, .094, .138), wr=.322, rim=.228, tw=.210, recul=.30, bp=-.21, cot=1.82, bw=.19, cf=.32, pf=2.2, cr=.21, prr=2.5, k_coin=.22, k_nez=.15, k_ep=.042, k_aile=.085, k_toit=.095, dome=.012, dl=-.01, fl=dict(pe=.065, ail=(.030, .038), creux=(.016, .42, .085), han=.022), affleur=None, petales=dict(n=5, demi=36, base=.40, evase=.30, tourne=.10, jeu=.010), av=av, ar=ar, pal=PAL((.10, .10, .11), (.065, .066, .070)), h=AN)
V2 = dict(etoile=etoile, gambetta=gambetta, jasmin=jasmin, nation=nation, vincennes=vincennes, odeon=odeon, voltaire=voltaire, opera=opera, daumesnil=daumesnil, invalides=invalides, alesia=alesia)
V3 = dict(menilmontant=menilmontant, convention=convention, abbesses=abbesses, bercy=bercy, monceau=monceau, chatelet=chatelet)
PARC.update(V2); PARC.update(V3); M.MODELES.update(PARC)
if __name__ == '__main__' and sys.argv[1] == 'feux': P1.feux(sys.argv[2], list(PARC) if len(sys.argv) < 4 else sys.argv[3].split(','))
elif __name__ == '__main__': P1.produire(sys.argv[1], {'all': list(PARC), 'v2': list(V2), 'v3': list(V3)}.get(sys.argv[2]) or sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else '0', 'sansint' not in sys.argv)

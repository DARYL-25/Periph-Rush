# v86 — véhicules de service lyonnais, d'après photos : pompiers, CRS, SAMU (deux livrées), SMUR, ambulance privée, patrouilleurs des routes nationales et du périphérique nord.
# Lettrages de service uniquement : aucun logo de société ou de constructeur.
import numpy as np
import livrees as V
from body import *
from carkit import *
JF, RF, BLC, NO = (.66, .86, .015), (.60, .012, .016), (.80, .81, .82), (.014, .015, .017); ORF, JO = (.86, .20, .008), (.90, .42, .010); BS, VS = (.010, .050, .46), (.004, .19, .085)
side = lambda m: m.N[:, 2] - .40; arr = lambda m: -m.N[:, 0] - .45
def boite(x0, x1, y0, y1): return lambda Q: np.minimum(np.minimum(Q[:, 0] - x0, x1 - Q[:, 0]), np.minimum(Q[:, 1] - y0, y1 - Q[:, 1]))
def vitre_cote(m, x0, x1, y0, y1, r=.05):
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for e, z, o in ((0, 10, (0, 23, 24, 18, 19, 20)), (.026, 1, (10,))): zone(m, 'sideA', lambda Q: sd_poly(Q, p, r) - e, z, only=o, mask=side)
def vitre_ar(m, y0, y1, z1, z0=.045, r=.06):
    p = [(z0, y0), (z1, y0), (z1 - .05, y1), (z0, y1)]
    for e, z, o in ((0, 10, (0, 23, 24)), (.022, 1, (10,))): zone(m, 'zy', lambda Q: sd_poly(Q, p, r) - e, z, only=o, mask=arr)
def bande(m, z, y0, y1, x0=-9, x1=9, only=(0, 23, 24)): zone(m, 'sideA', boite(x0, x1, y0, y1), z, only=only, mask=side)
def obliques(m, z, y0, y1, x0, x1, p, k=1., only=(0, 23, 24), f=.5):
    """bandes obliques sur le flanc"""
    zone(m, 'sideA', lambda Q: np.minimum(boite(x0, x1, y0, y1)(Q), (p * f / 2 - np.abs((Q[:, 0] + k * Q[:, 1]) % p - p / 2)) * .7), z, only=only, mask=side)
def capot(m, z, x0, p=.30, z1=.80, fond=None, xf=9):
    """capot à bandes obliques"""
    h = lambda m: np.minimum(m.N[:, 1] - .30, m.P[:, 0] - x0); w = lambda Q: np.minimum(z1 - Q[:, 1], xf - Q[:, 0])
    if fond: zone(m, 'xz', w, fond, only=(0,), mask=h)
    zone(m, 'xz', lambda Q: np.minimum(w(Q), (p / 4 - np.abs((Q[:, 0] * .55 - Q[:, 1]) % p - p / 2)) * .7), z, only=(fond or 0,), mask=h)
def tel15(C, S, m, x, y, h, num, col=BS, face='cote'):
    """cartouche « numéro d'urgence »"""
    w = h * .36; V.forme(C, S, m, face, [(x - w, y - h / 2), (x + w, y - h / 2), (x + w, y + h / 2), (x - w, y + h / 2)], BLC, r=.02, lod=1); V.texte(C, S, m, face, num, x, y - h * .12, h * .42, col, st='large', lod=1, up=.0055)
def etoile(C, S, m, x, y, r, col=BS, face='cote', **k):
    """étoile de vie à six branches"""
    def f(u, v): return np.max([np.minimum(r - np.abs(u * np.cos(a) + v * np.sin(a)), r * .30 - np.abs(-u * np.sin(a) + v * np.cos(a))) for a in np.radians((90, 30, 150))], 0)
    V.decal(C, S, m, face, f, (x, y, r * 1.02, r * 1.02), col, r, 2, **k)
def marche(C, S): C.add('det', outw(rbox((S['xr'] + .02, .385, 0), (.36, .055, 1.44), .012, 1)), (.30, .31, .32), lod=2)
def boitier(C, S, x0, x1, w, h, col, y=None):
    """caisson de toit caréné"""
    y = float(S['roofy']((x0 + x1) / 2)) if y is None else y; C.add('det', outw(rbox(((x0 + x1) / 2, y + h / 2 + .03, 0), (x1 - x0, h, w), .06, 3)), col)
    for x in (x0 + .25, x1 - .25): C.add('det', outw(rbox((x, y + .01, w * .42), (.10, .09, .08), .01, 1)), NO, mirror=True, lod=1)
def lampes(C, x, y, n, pas, r=.075, col=(.95, .30, .008)):
    """rangée de feux ronds orange tournés vers l'arrière"""
    for i in range(n): p = revolve([(.0005, .030), (r * .7, .024), (r, .004), (r, -.03), (.0005, -.03)], 18, crease=50); R = rot('y', 180); C.add('det', outw((p[0] @ R.T + [x, y, (i - (n - 1) / 2) * pas], p[1] @ R.T, p[2])), col, lod=2)
def tableau(C, S, x, w, h, y0=None, flip=0):
    """panneau lumineux noir à l'arrière du toit (éteint : le jeu y allume le message ou la flèche)"""
    y = float(S['roofy'](x)) + .05 if y0 is None else y0; C.add('det', outw(rbox((x, y + h / 2, 0), (.11, h, w), .012, 2)), NO); return y + h
def base(c, **k): return dict(c.fourgon(c) if hasattr(c, 'fourgon') else __import__('modeles').fourgon(c), **k)
def petit(c, **k): return dict(__import__('modeles').comete(c), **k)

def vsav69(c):
    """véhicule de secours à victimes des sapeurs-pompiers du Rhône : rouge, filets jaunes, arrière et capot rouge et jaune"""
    def L(m, S):
        vitre_cote(m, -2.28, -1.50, 1.42, 1.92); vitre_ar(m, 1.36, 2.02, .66); V.chevrons(m, 30, 31, .56, 2.26, .97, .46)
        bande(m, 18, .80, .87); bande(m, 18, 2.06, 2.11, x1=.45); zone(m, 'sideA', boite(.40, .45, .87, 2.11), 18, only=(0, 23, 24), mask=side); capot(m, 31, 1.15, .26, .74, fond=30); bande(m, 20, .48, .66, x0=-2.3, x1=1.0)
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'VEHICULE DE SECOURS ET D\'ASSISTANCE AUX VICTIMES', -.42, 1.12, .062, BLC, lod=1); V.texte(C, S, m, 'cote', 'SDMIS', .95, 1.12, .105, BLC); V.texte(C, S, m, 'cote', 'SAPEURS-POMPIERS', .95, .965, .050, BLC, lod=1); tel15(C, S, m, -.42, 1.72, .34, '18', RF)
        V.rampe(C, S, .62, 1.45); V.rampe(C, S, -2.30, 1.45); C.add('det', outw(rbox((-1.75, float(S['roofy'](-1.75)) + .07, 0), (.62, .15, .78), .05, 3)), BLC, lod=2); marche(C, S)
    return base(c, livree=L, marquage=T, couleurs={18: ('det', JO), 20: ('det', NO), 30: ('det', JF), 31: ('det', RF)}, antenne=(.1, 2.33))

def samu69(c):
    """SAMU de Lyon, livrée blanche à bande jaune"""
    def L(m, S):
        vitre_ar(m, 1.38, 2.00, .66); bande(m, 18, .80, 1.20); bande(m, 20, .855, .885, only=(18,)); bande(m, 20, .48, .62, x0=-2.3, x1=1.0); zone(m, 'zy', lambda Q: np.minimum(boite(-1, .80, .58, .70)(Q), (.10 - np.abs((Q[:, 1] + Q[:, 0]) % .30 - .15)) * .7), 31, only=(0, 23, 24), mask=arr)
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'SAMU de LYON', -.42, 1.045, .165, BS, st='large'); V.texte(C, S, m, 'cote', 'HOSPICES CIVILS DE LYON', -.42, .74, .058, BS, lod=1); tel15(C, S, m, -.05, 1.68, .30, '15'); etoile(C, S, m, -1.88, 1.68, .19); etoile(C, S, m, -.75, 1.68, .15)
        V.texte(C, S, m, 'arriere', 'SAMU de LYON', 0, 2.12, .105, BS, st='large'); tel15(C, S, m, -.38, 1.14, .24, '15', face='arriere'); V.texte(C, S, m, 'capot', 'SAMU 69', 0, 2.05, .17, BS, st='large'); V.dome(C, .62, float(S['roofy'](.62)) - .01, .60); V.rampe(C, S, -2.30, 1.25); marche(C, S)
    return base(c, livree=L, marquage=T, couleurs={18: ('det', JO), 20: ('det', (.80, .81, .82)), 31: ('det', RF)}, antenne=(.1, 2.33))

def samu69_j(c):
    """SAMU de Lyon, livrée jaune fluo à damier vert"""
    def L(m, S):
        vitre_ar(m, 1.38, 2.00, .66); V.chevrons(m, 30, 31, .56, 2.26, .97, .46)
        def f(Q): i = np.floor((Q[:, 0] + 3) / .46); j = np.floor((Q[:, 1] - .68) / .21); u = .23 - np.abs((Q[:, 0] + 3) % .46 - .23); v = .105 - np.abs((Q[:, 1] - .68) % .21 - .105); d = np.minimum(u, v); return np.minimum(np.where((i + j) % 2 == 0, d + 1e-6, -d - 1e-6), np.minimum(Q[:, 1] - .68, 1.10 - Q[:, 1]))
        zone(m, 'sideA', f, 19, only=(0, 23, 24), mask=side)
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'SAMU de LYON', -.42, 2.02, .165, BS, st='large'); V.texte(C, S, m, 'cote', 'HOSPICES CIVILS DE LYON', -.42, 1.20, .075, BS); tel15(C, S, m, -.05, 1.66, .32, '15'); etoile(C, S, m, -.75, 1.66, .17); etoile(C, S, m, -1.88, 1.66, .20)
        V.texte(C, S, m, 'arriere', 'SAMU de LYON', 0, 2.12, .105, BS, st='large'); etoile(C, S, m, .36, 1.14, .13, face='arriere'); V.texte(C, S, m, 'capot', 'SAMU 69', 0, 2.05, .17, BS, st='large'); V.rampe(C, S, .62, 1.40); V.rampe(C, S, -2.35, 1.40)
    return base(c, livree=L, marquage=T, couleurs={19: ('det', VS), 30: ('det', JF), 31: ('det', RF)}, antenne=(.1, 2.33))

def dirce(c):
    """patrouilleur des routes nationales (Centre-Est) : orange, courbes jaunes, arrière rouge et jaune, panneau lumineux de toit"""
    def L(m, S):
        vitre_ar(m, 1.30, 2.02, .70); V.chevrons(m, 30, 31, .56, 2.26, .97, .46)
        def arc(Q): r = np.hypot(Q[:, 0] + 2.95, Q[:, 1] - .35); return np.minimum(np.max([.95 - r, .115 - np.abs(r - 1.115), .105 - np.abs(r - 1.385), .03 - np.abs(r - 1.57)], 0), 9)
        zone(m, 'sideA', arc, 18, only=(0, 23, 24), mask=side)
        bande(m, 30, .98, 1.12, x1=1.35, only=(0, 23, 24, 18)); obliques(m, 31, .98, 1.12, -9, 1.35, .17, -1., only=(30,)); bande(m, 20, .48, .66, x0=-2.3, x1=1.0, only=(0, 23, 24, 18))
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'DIR', -1.88, 1.86, .30, BLC, st='large'); V.texte(C, S, m, 'cote', 'CENTRE-EST', -1.88, 1.57, .135, BLC); V.texte(C, S, m, 'cote', 'DIRECTION INTERDEPARTEMENTALE', -1.88, 1.205, .050, BLC, lod=1); V.texte(C, S, m, 'cote', 'DES ROUTES NATIONALES', -1.88, 1.145, .050, BLC, lod=1)
        V.texte(C, S, m, 'arriere', 'DIR', .46, 1.12, .15, BS, st='large'); V.texte(C, S, m, 'arriere', 'CENTRE-EST', .46, .97, .070, BS, lod=1)
        boitier(C, S, -2.30, -.60, 1.30, .17, ORF); y = float(S['roofy'](-2)); C.add('det', outw(rbox((-2.02, y + .27, 0), (1.45, .13, 1.66), .02, 2)), NO); lampes(C, -2.76, y + .27, 7, .22, .055); V.rampe(C, S, .62, .90, (.95, .32, .01)); marche(C, S)
    return base(c, livree=L, marquage=T, couleurs={18: ('det', JO), 20: ('det', NO), 30: ('det', JF), 31: ('det', RF)}, antenne=(.1, 2.33))

def autor(c):
    """patrouilleur du périphérique nord : blanc, bandeau jaune fluo, flèches rouges, arrière rouge et blanc"""
    def L(m, S):
        vitre_ar(m, 1.30, 1.96, .70); V.chevrons(m, 30, 31, .56, 2.00, .97, .40); zone(m, 'zy', boite(-1, .95, 2.00, 2.22), 18, only=(0, 23, 24), mask=arr); vitre_cote(m, -.55, .25, 1.45, 1.92); bande(m, 18, 2.00, 2.14, x1=.70)
        zone(m, 'sideA', boite(-1.95, -.95, .74, 1.24), 31, only=(0, 23, 24), mask=side)
        zone(m, 'sideA', lambda Q: np.minimum(boite(-9, -1.95, .74, 1.24)(Q), (.062 - np.abs((Q[:, 0] - Q[:, 1]) % .20 - .10)) * .7), 31, only=(0, 23, 24), mask=side)
        zone(m, 'sideA', lambda Q: np.minimum(boite(-.95, .55, .74, 1.24)(Q), (.050 - .012 * (Q[:, 0] + .95) - np.abs((Q[:, 0] + np.abs(Q[:, 1] - .99) * .9) % .25 - .125)) * .7), 31, only=(0, 23, 24), mask=side)
        zone(m, 'sideA', lambda Q: np.minimum(np.minimum(boite(1.0, 9, .74, 1.06)(Q), 9), (.085 - np.abs((Q[:, 0] - Q[:, 1]) % .28 - .14)) * .7), 31, only=(0, 23, 24), mask=side); bande(m, 20, .48, .66, x0=-2.3, x1=1.0)
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'SECURITE AUTOROUTE', -.42, 2.07, .085, NO, lod=1, pente=.15); V.texte(C, S, m, 'cote', 'SERVICE', .98, 1.235, .060, NO, lod=1, pente=.15); V.texte(C, S, m, 'cote', 'AUTOROUTE', .98, 1.155, .060, NO, lod=1, pente=.15)
        V.texte(C, S, m, 'arriere', 'SECURITE AUTOROUTE', 0, 2.10, .085, NO, lod=2); boitier(C, S, -2.55, -.60, 1.50, .26, BLC); lampes(C, -2.57, float(S['roofy'](-1.6)) + .16, 7, .20, .065); V.rampe(C, S, .62, .90, (.95, .32, .01)); marche(C, S)
    return base(c, livree=L, marquage=T, couleurs={18: ('det', JF), 20: ('det', NO), 30: ('det', BLC), 31: ('det', RF)}, antenne=(.1, 2.33))

def crs_blanc(c):
    """ancien fourgon des CRS : blanc, large bande bleue, filet rouge, panneau à flèche replié sur le toit"""
    BP = (.016, .022, .42)
    def L(m, S):
        for a, b in ((-2.20, -1.02), (-.90, .18)): vitre_cote(m, a, b, 1.24, 1.74, .07)
        vitre_ar(m, 1.18, 1.68, .70); V.chevrons(m, 30, 31, .98, 1.80, .95, .40); zone(m, 'zy', boite(-1, .95, .74, .98), 18, only=(0, 23, 24), mask=arr)
        zone(m, 'sideA', lambda Q: np.minimum(np.minimum(Q[:, 1] - .78 - .30 * sm(-1.5, -2.5, Q[:, 0]) - .20 * sm(1.7, 2.2, Q[:, 0]), 1.09 + .05 * sm(-1.5, -2.5, Q[:, 0]) - Q[:, 1]), 2.30 - Q[:, 0]), 18, only=(0, 23, 24), mask=side); bande(m, 31, .69, .73, x0=-1.42, x1=1.25); bande(m, 20, .40, .54, x0=-1.2, x1=1.3)
    def T(C, S, m):
        V.texte(C, S, m, 'cote', 'POLICE', -.12, .935, .185, BLC, st='large'); V.coin(C, S, m, 'cote', [(.74, 1.16), (1.02, 1.16), (1.00, .88), (.88, .72), (.76, .88)], V.RP, zones=(0, 18, 23)); V.texte(C, S, m, 'cote', 'CRS', .88, .99, .085, BLC, st='large', lod=1, up=.0055)
        V.texte(C, S, m, 'arriere', 'POLICE', .42, .86, .10, BLC, st='large'); V.texte(C, S, m, 'arriere', '17', -.62, .86, .09, BLC, st='large', lod=1); V.texte(C, S, m, 'capot', 'POLICE', 0, 1.92, .13, BS, st='large')
        y = float(S['roofy'](-1.4)); C.add('det', outw(rbox((-1.15, y + .10, 0), (1.9, .12, 1.25), .05, 3)), BLC); C.add('det', outw(rbox((-1.45, y + .20, 0), (1.25, .07, 1.20), .012, 2)), NO); V.dome(C, .42, float(S['roofy'](.42)) - .01, .48); V.dome(C, -2.25, float(S['roofy'](-2.25)) - .01, .55)
        for z in (.34, .62): C.add('det', outw(rbox((S['xf'] + .03, .52, z), (.09, .42, .13), .02, 2)), NO, mirror=True, lod=2)
        C.add('det', outw(rbox((S['xf'] + .0, .50, 0), (.06, .06, 1.1), .01, 1)), NO, lod=2)
    return petit(c, livree=L, marquage=T, couleurs={18: ('det', BP), 20: ('det', NO), 30: ('det', JF), 31: ('det', RF)}, antenne=(.1, 1.96))

def ambu(c):
    """ambulance privée : blanche, étoile de vie et damier bleus"""
    def L(m, S):
        for a, b in ((-2.20, -1.02), (-.90, .18)): vitre_cote(m, a, b, 1.24, 1.74, .07)
        vitre_ar(m, 1.18, 1.68, .70); bande(m, 20, .40, .56, x0=-1.2, x1=1.3); bande(m, 18, .80, .845, x0=-1.05, x1=.62); bande(m, 18, .93, .96, x0=-2.5, x1=-1.6); obliques(m, 18, .93, .96, 1.25, 2.1, .30, 0., f=.7)
        def f(Q): i = np.floor((Q[:, 0] + 3) / .10); j = np.floor((Q[:, 1] - .80) / .065); u = .05 - np.abs((Q[:, 0] + 3) % .10 - .05); v = .0325 - np.abs((Q[:, 1] - .80) % .065 - .0325); d = np.minimum(u, v); return np.minimum(np.where((i + j) % 2 == 0, d + 1e-6, -d - 1e-6), np.minimum(boite(-1.75, -1.05, .80, .995)(Q), .30 - np.abs(Q[:, 0] + 1.4) * .75))
        zone(m, 'sideA', f, 18, only=(0, 23, 24), mask=side)
    def T(C, S, m):
        etoile(C, S, m, .88, .96, .175, BS); etoile(C, S, m, 0, 1.95, .16, BS, face='capot'); etoile(C, S, m, .42, 1.00, .13, BS, face='arriere'); V.texte(C, S, m, 'arriere', 'AMBULANCE', -.28, .84, .085, BS, st='large'); V.texte(C, S, m, 'cote', 'AMBULANCE', -.35, .96, .085, BS, lod=1, st='large')
        V.dome(C, .42, float(S['roofy'](.42)) - .01, .42); V.dome(C, -2.25, float(S['roofy'](-2.25)) - .01, .42)
    return petit(c, livree=L, marquage=T, couleurs={18: ('det', BS), 20: ('det', NO)}, antenne=(.1, 1.96))
def chev(C, S, m, face, poly, p=.26, k=1., r=0, cote1=1):
    """adhésif à bandes rouges et jaunes découpé dans un contour (SUV)"""
    q = np.asarray(poly, float); c = (q.min(0) + q.max(0)) / 2; b = (q.max(0) - q.min(0)) / 2; P = q - c; z = (0, 23) if face != 'arriere' else (0, 2, 23, 21, 22)
    V.decal(C, S, m, face, lambda u, v: sd_poly(np.stack([u, v], 1), P, r), (*c, *b), JF, b[1], 3, zones=z); s = (lambda u: np.abs(u + c[0])) if face == 'arriere' else (lambda u: u)
    V.decal(C, S, m, face, lambda u, v: np.minimum(sd_poly(np.stack([u, v], 1), P, r), (p / 4 - np.abs((s(u) * k + v) % p - p / 2)) * .7), (*c, *b), RF, b[1], 2, zones=z, up=.0055)
def _mod(): import moderne; return moderne
def crs_auto():
    """CRS autoroutière : SUV gris, livrée 2020 et adhésifs rouge et jaune haute visibilité"""
    def T(C, S, m):
        a0, a1 = S['ax']; GR = (.05, .05, .055)
        V.mots(C, S, m, 'cote', .18, .83, .150, col1=GR, col2=GR) if 'col1' in V.mots.__code__.co_varnames else V.mots(C, S, m, 'cote', .18, .83, .150, col2=GR)
        V.coin(C, S, m, 'cote', [(.62, .93), (.80, .93), (.79, .76), (.71, .67), (.63, .76)], V.RP); V.texte(C, S, m, 'cote', 'CRS', .71, .82, .060, BLC, st='large', lod=1, up=.0055); V.drapeau(C, S, m, (-.42, .80), .22)
        V.coin(C, S, m, 'cote', [(a0 - .06, .97), (a0 - .52, .97), (a0 - .44, .80)], V.BP); V.forme(C, S, m, 'cote', [(-.64, .96), (-.80, .73), (-1.02, .72), (-1.22, .82), (-1.62, .82), (-1.84, .70), (-1.84, .87), (-1.45, .945), (-1.00, .87)], V.RP)
        yl = lambda x: 1.035 + .028 * np.clip((.9 - x) / 2.6, 0, 1); V.decal_sym(C, S, m, lambda P: np.minimum(np.minimum(.032 - np.abs((P[:, 0] + 3) % .095 - .0475), .014 - np.abs(P[:, 1] - yl(P[:, 0]))), np.minimum(P[:, 0] + 2.0, 1.15 - P[:, 0])), (-.42, 1.05), (1.58, .035), JF, lod=1)
        chev(C, S, m, 'cote', [(-.98, .44), (.90, .44), (.90, .58), (-.98, .62)], .20, -1.); chev(C, S, m, 'cote', [(-2.30, .46), (-1.86, .46), (-1.86, .66), (-1.98, .84), (-2.30, .88)], .26, 1.)
        chev(C, S, m, 'arriere', [(-.66, .56), (.66, .56), (.66, .64), (-.66, .64)], .20); chev(C, S, m, 'arriere', [(-.60, 1.085), (.60, 1.085), (.59, 1.15), (-.59, 1.15)], .20)
        for s in (1, -1): chev(C, S, m, 'arriere', [(s * .44, .36), (s * .86, .36), (s * .86, .50), (s * .44, .50)], .24)
        V.mots(C, S, m, 'arriere', .12, .83, .075, col2=V.GF); V.texte(C, S, m, 'arriere', '17', -.50, .72, .07, V.BP, lod=1, st='large'); V.coin(C, S, m, 'arriere', [(-.20, .90), (-.31, .90), (-.305, .80), (-.255, .745), (-.205, .80)], V.RP)
        chev(C, S, m, 'capot', [(-.62, 1.98), (.62, 1.98), (.62, 2.10), (-.62, 2.10)], .22)
        V.rampe(C, S, -.05, 1.16); V.dome(C, -1.05, float(S['roofy'](-1.05)) - .01, 0, (.45, .46, .48), .055, .12, False)
    return dict(_mod().brigade(), marquage=T, plR=.47)
def smur_ly():
    """SMUR : SUV jaune fluo, bandes et lettrage bleus"""
    def T(C, S, m):
        b = lambda x0, x1, f, h: (lambda P: np.minimum(np.minimum(P[:, 0] - x0, x1 - P[:, 0]), h - np.abs(P[:, 1] - f(P[:, 0]))))
        for d, h in ((0, .030), (-.062, .010), (.050, .006)): f = lambda x, d=d: .985 + d - .030 * np.clip(x, 0, 2) + .012 * np.clip(-x, 0, 2); V.decal_sym(C, S, m, b(-2.05, 1.62, f, h), (-.2, .985 + d), (1.86, h + .05), BS, lod=3 if h > .02 else 1)
        V.texte(C, S, m, 'cote', 'SMUR', -.30, .785, .205, BS, st='large'); V.texte(C, S, m, 'cote', "SERVICE MOBILE D'URGENCE ET DE REANIMATION", -.10, .635, .048, BS, lod=1); etoile(C, S, m, .74, .80, .085)
        V.texte(C, S, m, 'arriere', 'SMUR', 0, .84, .13, BS, st='large'); chev(C, S, m, 'arriere', [(-.66, .56), (.66, .56), (.66, .64), (-.66, .64)], .20); chev(C, S, m, 'capot', [(-.60, 1.86), (.60, 1.86), (.60, 2.02), (-.60, 2.02)], .24)
        for s in (1, -1): chev(C, S, m, 'arriere', [(s * .44, .36), (s * .86, .36), (s * .86, .50), (s * .44, .50)], .24)
        V.texte(C, S, m, 'capot', 'SMUR', 0, 1.50, .17, BS, st='large'); V.rampe(C, S, -.05, 1.16)
    return dict(_mod().brigade(), marquage=T, plR=.47)
MODELS = {f.__name__: f for f in (vsav69, samu69, samu69_j, dirce, autor, crs_blanc, ambu)}
SUV = dict(crs_auto=crs_auto, smur_ly=smur_ly)

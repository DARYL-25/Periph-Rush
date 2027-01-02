import numpy as np
from carkit import sm
# Proportions de chaque modèle (mètres). Y : hauteurs réelles correspondant aux hauteurs de référence YR[1:] (dessous, bas de caisse, bouclier, arête, épaule basse, épaule, ceinture).
# g : 4 anneaux du vitrage (x avant, x arrière, retrait latéral). dlo : (bas avant, haut avant, haut arrière, bas arrière, pointe arrière).
YL = (.185, .285, .50, .66, .77, .87, .96)

def lutece(c): return dict(wb=2.56, wr=.322, hw=.885, xf=2.022, xr=-2.022, a0=1.235, bp=-.345, cowl=.60, Y=YL, g=[(.985, -1.895, .105), (.700, -1.800, .145), (.370, -1.675, .205), (.075, -1.575, .270)],
    belt_pts=[(-2.1, 1.03), (-1.9, 1.02), (-1.5, .995), (-.6, .950), (.3, .918), (.62, .915), (1.0, .968), (1.2, .98)], edge_pts=[(-2.0, 1.27), (-1.62, 1.318), (-1.45, 1.335), (-1.0, 1.378), (-.4, 1.400), (-.05, 1.392), (.10, 1.382), (.4, 1.33)],
    roof_pts=[(-1.7, 1.35), (-1.5, 1.378), (-1.2, 1.416), (-.6, 1.452), (-.15, 1.446), (.05, 1.425), (.2, 1.39)], roofline=(-.12, -1.35), dlo=(.58, -.02, -1.16, -1.30, (-1.335, 1.075)), mt=((-1.10, .10), (.40, 0)),
    ws=[(-1, .972), (.69, .972), (.545, 1.372), (-1, 1.395)], rw=[(-1, 1.03), (.63, 1.045), (.545, 1.300), (-1, 1.325)], bequet=(-1.605, 1.352, 1.10), plF=.53, plR=.52, av=c.av_lame, ar=c.ar_lame)

def mistral(c): return dict(wb=2.50, wr=.312, hw=.865, xf=1.865, xr=-1.885, a0=1.155, bp=-.38, cowl=.60, Y=(.19, .295, .52, .70, .82, .92, 1.01), nose=.75, tail=.7, yr=[.300, .310, .370, .450, .540, .660, .775, .880, .955], pf=(2.6, 2.5), pr=(2.5, 2.6), g=[(.985, -1.790, .095), (.760, -1.735, .125), (.500, -1.655, .170), (.255, -1.590, .225)], rsd=(.60, .46, .34, .26),
    belt_pts=[(-2.1, 1.05), (-1.8, 1.045), (-1.4, 1.02), (-.6, .990), (.3, .965), (.62, .962), (1.0, 1.01), (1.2, 1.02)], edge_pts=[(-2.0, 1.36), (-1.65, 1.395), (-1.40, 1.42), (-1.0, 1.448), (-.4, 1.468), (.05, 1.462), (.25, 1.452), (.5, 1.42)],
    roof_pts=[(-1.7, 1.42), (-1.5, 1.452), (-1.2, 1.488), (-.6, 1.515), (0, 1.512), (.2, 1.497), (.35, 1.47)], roofline=(0, -1.35), dlo=(.56, .14, -1.24, -1.30, (-1.36, 1.12)), mt=((-1.08, .08), (.44, 0)), ws=[(-1, 1.015), (.71, 1.015), (.585, 1.44), (-1, 1.465)], rw=[(-1, 1.075), (.64, 1.09), (.58, 1.372), (-1, 1.395)],
    bequet=(-1.60, 1.425, 1.12), plF=.50, plR=.53, av=c.av_retro, ar=c.ar_retro, toit=10, retro=('det', c.K), bqm=('det', c.K), jante=dict(n=4, w=.052, twin=.22, evase=.15), rim=.222, tw=.195, arch=.026, garde=.045, flank=dict(creux=.022, aile=.026, yc=.76, sc=.0), antenne=(-1.30, 1.49), capot=[(1.86, 0), (1.85, .30), (1.79, .48), (1.60, .60), (1.2, .68), (.86, .72)])

def aurore(c): return dict(wb=2.67, wr=.328, hw=.905, xf=2.17, xr=-2.17, a0=1.315, bp=-.37, cowl=.64, Y=(.18, .28, .49, .645, .75, .85, .94), pf=(2.6, 2.25), g=[(1.03, -2.045, .110), (.725, -1.925, .150), (.380, -1.770, .210), (.060, -1.640, .275)],
    belt_pts=[(-2.3, 1.035), (-2.05, 1.03), (-1.6, 1.0), (-.6, .940), (.3, .902), (.66, .898), (1.05, .955), (1.25, .965)], edge_pts=[(-2.1, 1.24), (-1.70, 1.295), (-1.50, 1.318), (-1.0, 1.366), (-.4, 1.392), (-.05, 1.384), (.10, 1.372), (.4, 1.32)],
    roof_pts=[(-1.8, 1.325), (-1.6, 1.355), (-1.2, 1.405), (-.6, 1.442), (-.15, 1.438), (.05, 1.417), (.2, 1.38)], roofline=(-.12, -1.42), dlo=(.62, -.03, -1.24, -1.42, (-1.47, 1.06)), mt=((-1.17, .10), (.42, 0)), ws=[(-1, .960), (.70, .960), (.545, 1.362), (-1, 1.385)], rw=[(-1, 1.045), (.63, 1.06), (.54, 1.278), (-1, 1.302)],
    bequet=(-1.695, 1.330, 1.12), plF=.40, plR=.50, av=c.av_sport, ar=c.ar_bandeau, flank=dict(creux=.036, yl=.42, sl=.08, ar=.014, yc=.725, sc=.045), jante=dict(n=5, w=.060, twin=0, evase=.55, courbe=.10), rim=.242, antenne=(-1.38, 1.41))

def concorde(c): return dict(wb=2.80, wr=.335, hw=.92, xf=2.34, xr=-2.34, a0=1.43, bp=-.33, cowl=.74, Y=(.18, .28, .49, .645, .755, .855, .945), yr=[.235, .250, .330, .430, .540, .680, .800, .925, 1.03], tail=.55, g=[(1.14, -1.93, .110), (.820, -1.70, .155), (.440, -1.42, .215), (.120, -1.19, .280)], rsd=(.42, .36, .32, .28), pf=(2.6, 2.25),
    belt_pts=[(-2.4, 1.055), (-2.0, 1.045), (-1.6, .992), (-.6, .938), (.3, .903), (.76, .900), (1.15, .955), (1.35, .965)], edge_pts=[(-1.9, 1.24), (-1.45, 1.318), (-1.20, 1.346), (-.8, 1.376), (-.35, 1.392), (0, 1.384), (.16, 1.372), (.5, 1.31)],
    roof_pts=[(-1.6, 1.30), (-1.3, 1.368), (-1.0, 1.408), (-.5, 1.443), (-.05, 1.438), (.12, 1.417), (.3, 1.375)], roofline=(-.06, -1.0), dlo=(.72, .02, -1.12, -1.58, (-1.66, 1.055)), mt=((-1.22, -.50), (.50, 0)), mont=.032, ws=[(-1, .962), (.71, .962), (.545, 1.36), (-1, 1.385)], rw=[(-1, 1.060), (.60, 1.075), (.50, 1.325), (-1, 1.348)],
    plF=.40, plR=.60, av=c.av_calandre, ar=c.ar_fin, jonc=1, flank=dict(creux=.028, yc=.74, sc=.035, ar=.012), jante=dict(n=10, w=.030, twin=0, evase=.25), rim=.245, tw=.225, antenne=(-1.02, 1.413), poi=.79, trappe=-.06)

def riviera(c): return dict(wb=2.73, wr=.328, hw=.91, xf=2.24, xr=-2.38, a0=1.37, bp=-.33, cowl=.68, Y=(.18, .28, .49, .645, .75, .85, .94), g=[(1.08, -2.27, .110), (.770, -2.175, .150), (.410, -2.045, .205), (.085, -1.945, .265)], pf=(2.6, 2.25),
    belt_pts=[(-2.5, 1.02), (-2.2, 1.015), (-1.6, .985), (-.6, .935), (.3, .902), (.70, .899), (1.09, .955), (1.3, .965)], edge_pts=[(-2.4, 1.29), (-2.05, 1.330), (-1.70, 1.358), (-1.0, 1.392), (-.4, 1.402), (-.02, 1.392), (.12, 1.380), (.45, 1.32)],
    roof_pts=[(-2.1, 1.352), (-1.9, 1.382), (-1.5, 1.42), (-.7, 1.452), (-.1, 1.446), (.08, 1.425), (.24, 1.385)], roofline=(-.10, -1.72), dlo=(.66, -.01, -1.86, -1.98, (-2.02, 1.07)), mt=((-1.18, .06), (.46, 0)), ws=[(-1, .960), (.70, .960), (.55, 1.368), (-1, 1.392)], rw=[(-1, 1.035), (.64, 1.05), (.565, 1.312), (-1, 1.338)],
    bequet=(-1.985, 1.358, 1.12), plF=.40, plR=.52, av=c.av_calandre, ar=c.ar_bandeau, jonc=1, barres=(-.25, -1.75), jante=dict(n=5, w=.034, twin=.13, evase=.2), rim=.242, antenne=(-1.62, 1.428), flank=dict(ar=.012, yc=.735, sc=.04), trappe=-.20)

def atlas(c): return dict(wb=2.68, wr=.358, hw=.925, xf=2.215, xr=-2.235, a0=1.345, bp=-.36, cowl=.66, Y=(.245, .385, .625, .80, .92, 1.025, 1.11), nose=.65, tail=.7, hood=.02, pf=(2.7, 2.5), pr=(2.5, 2.6), g=[(1.06, -2.115, .110), (.785, -2.030, .150), (.460, -1.915, .205), (.165, -1.820, .265)], rsd=(.62, .48, .36, .26),
    belt_pts=[(-2.4, 1.19), (-2.1, 1.185), (-1.6, 1.15), (-.6, 1.105), (.3, 1.072), (.68, 1.068), (1.06, 1.13), (1.3, 1.14)], edge_pts=[(-2.3, 1.45), (-1.92, 1.492), (-1.60, 1.522), (-1.0, 1.560), (-.4, 1.576), (.0, 1.568), (.18, 1.556), (.5, 1.50)],
    roof_pts=[(-2.0, 1.515), (-1.8, 1.545), (-1.4, 1.588), (-.7, 1.625), (-.05, 1.620), (.14, 1.600), (.3, 1.56)], roofline=(-.05, -1.60), dlo=(.64, .06, -1.42, -1.58, (-1.62, 1.235)), mt=((-1.24, .08), (.48, 0)), ws=[(-1, 1.135), (.72, 1.135), (.565, 1.544), (-1, 1.57)], rw=[(-1, 1.205), (.66, 1.22), (.575, 1.475), (-1, 1.50)],
    bequet=(-1.865, 1.520, 1.16), plF=.545, plR=.68, av=c.av_suv, ar=c.ar_suv, arch=.052, garde=.055, bas=.36, barres=(-.25, -1.65), jante=dict(n=5, w=.042, twin=.20, evase=.25), rim=.248, tw=.225, antenne=(-1.62, 1.590), ret=1.08, flank=dict(creux=.034, aile=.030, yl=.46, yc=.75, sc=.02, ar=.012))

def odyssee(c): return dict(wb=2.80, wr=.335, hw=.925, xf=2.255, xr=-2.295, a0=1.39, bp=-.30, cowl=.86, Y=(.20, .32, .56, .74, .865, .965, 1.05), nose=.8, tail=.7, g=[(1.30, -2.165, .105), (.985, -2.095, .140), (.625, -1.995, .190), (.300, -1.915, .245)], pr=(2.5, 2.6), rsd=(.62, .48, .36, .26),
    belt_pts=[(-2.4, 1.12), (-2.1, 1.115), (-1.6, 1.085), (-.6, 1.035), (.4, .998), (.88, .992), (1.27, 1.045), (1.45, 1.055)], edge_pts=[(-2.3, 1.48), (-2.0, 1.516), (-1.65, 1.548), (-1.0, 1.590), (-.3, 1.608), (.12, 1.598), (.32, 1.582), (.65, 1.51)],
    roof_pts=[(-2.1, 1.54), (-1.9, 1.572), (-1.5, 1.612), (-.7, 1.655), (.05, 1.650), (.27, 1.628), (.45, 1.58)], roofline=(.05, -1.70), dlo=(.84, .20, -1.72, -1.84, (-1.90, 1.18)), mt=((-1.16, .05), (.55, -.10)), ws=[(-1, 1.050), (.73, 1.050), (.585, 1.568), (-1, 1.596)], rw=[(-1, 1.135), (.67, 1.15), (.60, 1.498), (-1, 1.525)],
    bequet=(-1.955, 1.545, 1.18), plF=.45, plR=.60, av=c.av_calandre, ar=c.ar_lame, jonc=1, barres=(-.15, -1.75), jante=dict(n=5, w=.036, twin=.18), rim=.244, antenne=(-1.66, 1.612), flank=dict(yc=.745))

def furia(c): return dict(wb=2.88, wr=.350, hw=.945, xf=2.375, xr=-2.365, a0=1.455, bp=-.36, cowl=.66, Y=(.155, .25, .455, .605, .715, .815, .905), yr=[.235, .250, .330, .430, .540, .680, .800, .915, 1.005], tail=.5, g=[(1.06, -2.12, .125), (.745, -1.72, .175), (.375, -1.28, .240), (.065, -.92, .310)], rsd=(.40, .40, .36, .30), pf=(2.5, 2.1),
    belt_pts=[(-2.4, 1.01), (-2.12, 1.000), (-1.6, .945), (-.6, .895), (.3, .862), (.68, .860), (1.07, .915), (1.3, .925)], edge_pts=[(-1.9, 1.15), (-1.40, 1.232), (-1.05, 1.275), (-.7, 1.305), (-.3, 1.322), (-.02, 1.316), (.10, 1.305), (.4, 1.25)],
    roof_pts=[(-1.4, 1.225), (-1.1, 1.300), (-.8, 1.345), (-.4, 1.372), (-.05, 1.366), (.08, 1.346), (.2, 1.31)], roofline=(-.10, -.78), dlo=(.64, -.04, -.98, -1.60, (-1.68, 1.02)), mt=((-1.16, -.70), (.44, 0)), mont=.030, ws=[(-1, .920), (.70, .920), (.52, 1.292), (-1, 1.315)], rw=[(-1, 1.012), (.58, 1.020), (.44, 1.245), (-1, 1.272)],
    plF=.36, plR=.52, av=c.av_sport, ar=c.ar_fin, flank=dict(creux=.040, aile=.034, yl=.42, sl=.10, ar=.014, yc=.73, sc=.05), jante=dict(n=10, w=.026, twin=0, evase=.1), rim=.270, tw=.245, garde=.036, voie=.036, antenne=(-.80, 1.352), poi=.79, retro=('det', c.K), seat=(-.12, -.09), dash=(.62, .80))

def cargo(c): return dict(wb=3.27, wr=.345, hw=.975, xf=2.62, xr=-2.62, a0=1.70, bp=.22, cowl=1.34, Y=(.22, .33, .66, .88, 1.00, 1.09, 1.16), nose=.75, tail=.20, galbe=.40, pf=(2.6, 2.5), pr=(3.8, 5.0), g=[(1.80, -2.600, .030), (1.48, -2.590, .055), (1.12, -2.570, .095), (.80, -2.545, .145)], prg=(3.8, 5.0), rsd=(1.05, 1.04, 1.02, .99), wsd=.34, bowg=.008, bow=.012,
    belt_pts=[(-2.7, 1.20), (-1.0, 1.20), (.3, 1.165), (1.0, 1.130), (1.36, 1.122), (1.78, 1.168), (1.95, 1.175)], edge_pts=[(-2.7, 1.850), (-1.6, 1.872), (-.4, 1.882), (.5, 1.875), (.70, 1.862), (.82, 1.846), (1.2, 1.75)],
    roof_pts=[(-2.6, 1.898), (-2.3, 1.922), (-1.2, 1.945), (-.1, 1.950), (.58, 1.936), (.78, 1.910), (.98, 1.86)], roofline=(.52, -2.30), crown=.040, dlo=(1.32, .70, 0, 0, None), panneau=.32, mt=((1.10, 0),), ws=[(-1, 1.172), (.82, 1.172), (.70, 1.812), (-1, 1.838)], rw=None,
    panneaux=((-1.00, .10), (-2.36, -1.12)), rail=(-2.30, -1.06), coulisse=-1.06, feux=(.70, 1.36), plF=.62, plR=.56, av=c.av_van, ar=c.ar_van, retro=('det', c.K2), ret=1.25, jante=dict(n=10, w=.034, twin=0, evase=.1, plein=1), rim=.215, tw=.215, arch=.026, garde=.052, bas=.44, poi=.80, antenne=(.45, 1.955), flank=dict(creux=.012, aile=.020, yc=.80, sc=0, ar=.004), capot=[(1.93, 0), (1.92, .35), (1.84, .56), (1.66, .68), (1.4, .74), (1.1, .77)])
def comete(c): return dict(cargo(c), xf=2.58, xr=-2.58, a0=1.70, wb=3.22, Y=(.21, .32, .68, .92, 1.045, 1.125, 1.185), nose=.6, belt_pts=[(-2.7, 1.225), (-1.0, 1.225), (.3, 1.190), (1.0, 1.158), (1.36, 1.150), (1.78, 1.198), (1.95, 1.205)], ws=[(-1, 1.202), (.83, 1.202), (.70, 1.812), (-1, 1.838)], g=[(1.86, -2.560, .030), (1.52, -2.552, .055), (1.13, -2.535, .095), (.80, -2.512, .145)], av=c.av_van2, feux=(.66, 1.12), jante=dict(n=12, w=.026, twin=0, evase=0, plein=1), panneaux=((-.98, .10), (-2.32, -1.10)), rail=(-2.26, -1.04), coulisse=-1.04)

def lumineux(C, S, m, c, x):
    """« TAXI PARISIEN » : dôme trapézoïdal blanc sur son socle (les voyants vert / rouge sont posés par le jeu, juste dessous)"""
    y = float(S['roofy'](x)); t = lambda P: np.stack([P[:, 0], P[:, 1], P[:, 2] * (1 - .30 * np.clip((P[:, 1] + .065) / .13, 0, 1))], 1); C.add('det', c.outw(c.rbox((x, y + .010, 0), (.17, .03, .50), .012, 2)), c.K); C.add('det', c.outw(c.rbox((x, y + .118, 0), (.115, .130, .46), .028, 3, None, t)), (.84, .85, .85))
    import gros as G; Z = {'lod': S['lod']}
    for s in (1, -1): G.plan(C, Z, 'TAXI', s, 0, y + .142, .056, (.60, .012, .015), x + s * .0585, st='large', lod=1, axe='x'); G.plan(C, Z, 'PARISIEN', s, 0, y + .083, .030, (.012, .012, .014), x + s * .0585, st='large', lod=1, axe='x')
def _taxi(num, tel):
    VT = (.16, .50, .03)
    def T(C, S, m):
        c = __import__('cars'); lumineux(C, S, m, c, -.02 if S['roofline'][0] > -.09 else -.12); yb = S['plR'] + .155
        V.forme(C, S, m, 'arriere', [(-.10, yb - .030), (.035, yb - .030), (.075, yb + .030), (-.06, yb + .030)], VT); V.texte(C, S, m, 'arriere', 'TAXIS', -.235, yb, .044, V.BC2, st='large', lod=1); V.texte(C, S, m, 'arriere', 'PARIS', -.012, yb, .036, (.02, .02, .02), st='large', lod=1, up=.006); V.texte(C, S, m, 'arriere', tel, .24, yb, .044, V.BC2, st='large', lod=1)
        V.texte(C, S, m, 'cote', 'TAXI PARISIEN  ' + num, float(S['X'](-.70)), float(S['belt'](-1.)) - .085, .042, V.BC2, lod=1)
    return T
def taxi(c): return dict(concorde(c), marquage=_taxi('2614', 'ECO'), antenne=(-1.02, 1.413))
def taxi_b(c): return dict(riviera(c), marquage=_taxi('7523', 'ECO'), antenne=(-1.62, 1.428))
def vtc(c):
    """voiture avec chauffeur : grand disque turquoise à cheval sur les portes"""
    B = (.0, .34, .40); 
    def T(C, S, m):
        x = S['bp'] + .02; y = .60; f = lambda P: np.minimum(.52 - np.hypot(P[:, 0] - x, (P[:, 1] - y) * 1.15), .905 - P[:, 1]); V.decal_sym(C, S, m, f, (x, y), (.52, .46), B, zones=(0,)); V.decal_sym(C, S, m, lambda P: np.minimum(.018 - np.abs(np.hypot(P[:, 0] - x, (P[:, 1] - y) * 1.15) - .455), .905 - P[:, 1]), (x, y), (.50, .46), (.93, .62, .03), zones=(0,), up=.0045)
        V.texte(C, S, m, 'cote', 'VTC', x, .655, .205, V.BC2, st='large', up=.006); V.texte(C, S, m, 'cote', 'PARIS', x, .435, .085, V.BC2, st='large', up=.006, lod=1); V.texte(C, S, m, 'arriere', 'VTC PARIS', 0, S['plR'] + .160, .050, B, st='large', lod=1)
    return dict(riviera(c), marquage=T, couleurs={}, jonc=0)
def auto_ecole(c): return dict(mistral(c), extra=c.enseigne((.80, .80, .78), 0, (.05, .25, .08)))

def tramontane(c): return dict(wb=2.62, wr=.338, hw=.895, xf=2.095, xr=-2.095, a0=1.275, bp=-.36, cowl=.62, Y=(.225, .355, .585, .755, .870, .970, 1.055), nose=.7, tail=.75, hood=.01, pf=(2.7, 2.45), pr=(2.5, 2.6), g=[(1.01, -1.985, .105), (.740, -1.895, .145), (.420, -1.775, .200), (.130, -1.675, .260)], rsd=(.62, .48, .36, .26),
    belt_pts=[(-2.3, 1.14), (-2.0, 1.13), (-1.5, 1.09), (-.6, 1.045), (.3, 1.012), (.64, 1.008), (1.01, 1.07), (1.2, 1.08)], edge_pts=[(-2.1, 1.37), (-1.74, 1.412), (-1.45, 1.445), (-1.0, 1.482), (-.4, 1.500), (-.02, 1.492), (.15, 1.480), (.45, 1.42)],
    roof_pts=[(-1.8, 1.44), (-1.6, 1.472), (-1.25, 1.512), (-.65, 1.548), (-.08, 1.542), (.11, 1.522), (.26, 1.48)], roofline=(-.06, -1.45), dlo=(.60, .03, -1.26, -1.42, None), mt=((-1.14, .08), (.44, 0)), ws=[(-1, 1.072), (.70, 1.072), (.555, 1.468), (-1, 1.492)], rw=[(-1, 1.145), (.63, 1.16), (.555, 1.395), (-1, 1.42)],
    bequet=(-1.715, 1.443, 1.12), bqm=('det', c.K), plF=.52, plR=.62, av=c.av_masque, ar=c.ar_masque, arch=.045, garde=.052, bas=.34, toit=10, montant=(-1.72, -1.30), retro=('det', c.K), jante=dict(n=6, w=.050, twin=0, evase=.30), rim=.240, tw=.215, antenne=(-1.42, 1.492), flank=dict(creux=.030, aile=.028, yl=.45, yc=.765, sc=.01, ar=.013))

def meridien(c): return dict(wb=2.80, wr=.352, hw=.930, xf=2.255, xr=-2.255, a0=1.435, bp=-.34, cowl=.82, Y=(.205, .325, .565, .735, .850, .950, 1.035), nose=.75, tail=.7, pf=(2.6, 2.4), pr=(2.4, 2.5), g=[(1.27, -2.150, .110), (.955, -2.040, .150), (.590, -1.885, .210), (.255, -1.750, .275)], rsd=(.62, .48, .36, .26),
    belt_pts=[(-2.4, 1.125), (-2.1, 1.115), (-1.6, 1.07), (-.6, 1.018), (.4, .985), (.84, .980), (1.27, 1.035), (1.45, 1.045)], edge_pts=[(-2.2, 1.36), (-1.82, 1.415), (-1.5, 1.455), (-1.0, 1.500), (-.3, 1.526), (.08, 1.518), (.27, 1.504), (.6, 1.44)],
    roof_pts=[(-1.9, 1.445), (-1.7, 1.480), (-1.3, 1.528), (-.6, 1.574), (.02, 1.568), (.23, 1.546), (.40, 1.50)], roofline=(.02, -1.52), dlo=(.80, .15, -1.36, -1.54, (-1.60, 1.155)), mt=((-1.20, .08), (.56, 0)), ws=[(-1, 1.040), (.73, 1.040), (.575, 1.492), (-1, 1.518)], rw=[(-1, 1.135), (.65, 1.15), (.56, 1.398), (-1, 1.425)],
    bequet=(-1.805, 1.442, 1.14), plF=.47, plR=.57, av=c.av_ruban, ar=c.ar_ruban, arch=.022, garde=.050, bas=.31, jante=dict(n=5, w=.075, twin=0, evase=.35, courbe=.06), rim=.258, tw=.225, antenne=(-1.48, 1.508), poi=.80, flank=dict(creux=.036, aile=.026, yl=.44, sl=.06, yc=.755, sc=.03, ar=.012))

def fourgon(c): return dict(galbe=.40, panneaux=((-1.12, .28), (-2.52, -1.24)), rail=(-2.45, -1.18), coulisse=-1.18, feux=(.66, 1.32), wb=3.55, wr=.355, hw=1.00, xf=2.80, xr=-2.80, a0=1.84, bp=.42, cowl=1.50, Y=(.26, .40, .78, 1.00, 1.13, 1.23, 1.31), nose=.70, tail=.20, pf=(2.7, 2.6), pr=(3.6, 4.6), g=[(1.94, -2.785, .028), (1.66, -2.780, .048), (1.35, -2.765, .085), (1.08, -2.745, .135)], prg=(3.6, 4.6), rsd=(1.02, 1.01, 1.0, .98), wsd=.36, bowg=.010, bow=.014,
    belt_pts=[(-2.9, 1.355), (-1.0, 1.350), (.4, 1.310), (1.1, 1.275), (1.52, 1.268), (1.94, 1.320), (2.1, 1.33)], edge_pts=[(-2.9, 2.205), (-1.6, 2.225), (-.2, 2.232), (.7, 2.222), (.96, 2.206), (1.10, 2.186), (1.5, 2.05)],
    roof_pts=[(-2.8, 2.262), (-2.4, 2.288), (-1.2, 2.312), (0, 2.316), (.8, 2.298), (1.04, 2.266), (1.25, 2.20)], roofline=(.75, -2.45), crown=.045, dlo=(1.48, .98, 0, 0, None), panneau=.53, mt=((1.30, 0),), ws=[(-1, 1.325), (.84, 1.325), (.735, 2.08), (-1, 2.11)], rw=None,
    plF=.70, plR=.55, av=c.av_fourgon, ar=c.ar_van, retro=('det', c.K2), ret=1.40, jante=dict(n=8, w=.044, twin=0, evase=.2, plein=1), rim=.218, tw=.225, arch=.030, garde=.060, bas=.42, poi=.80, antenne=(.55, 2.300), flank=dict(creux=.014, aile=.020, yc=.77, sc=0, ar=.004), capot=[(1.93, 0), (1.92, .35), (1.84, .56), (1.70, .66), (1.5, .73), (1.3, .77)])

import livrees as V
def brigade(c): return dict(wb=2.84, wr=.356, hw=.925, xf=2.32, xr=-2.32, a0=1.42, bp=-.34, cowl=.74, Y=(.235, .370, .615, .790, .905, 1.010, 1.095), nose=.62, tail=.55, hood=.02, pf=(2.8, 2.6), pr=(2.7, 2.9), g=[(1.14, -2.235, .105), (.865, -2.165, .140), (.540, -2.070, .190), (.245, -1.985, .245)], rsd=(.62, .48, .36, .26),
    belt_pts=[(-2.5, 1.17), (-2.2, 1.165), (-1.7, 1.13), (-.6, 1.088), (.4, 1.055), (.76, 1.050), (1.14, 1.115), (1.35, 1.125)], edge_pts=[(-2.4, 1.50), (-2.06, 1.535), (-1.70, 1.560), (-1.0, 1.588), (-.4, 1.598), (.08, 1.588), (.26, 1.576), (.6, 1.51)],
    roof_pts=[(-2.2, 1.555), (-2.0, 1.585), (-1.5, 1.622), (-.7, 1.648), (.0, 1.642), (.22, 1.622), (.38, 1.58)], roofline=(.02, -1.78), dlo=(.72, .14, -1.80, -1.94, (-1.99, 1.225)), mt=((-1.24, .05), (.56, 0)), ws=[(-1, 1.120), (.735, 1.120), (.59, 1.566), (-1, 1.592)], rw=[(-1, 1.185), (.67, 1.20), (.595, 1.515), (-1, 1.54)],
    bequet=(-2.030, 1.562, 1.18), plF=.555, plR=.700, av=c.av_brigade, ar=c.ar_brigade, arch=.050, garde=.055, bas=.36, barres=(-.20, -1.85), jante=dict(n=5, w=.040, twin=.19, evase=.2), rim=.246, tw=.225, antenne=(-1.80, 1.612), ret=1.05, flank=dict(creux=.030, aile=.028, yl=.46, yc=.76, sc=.02, ar=.012))
def _polT(C, S, m):
    a0 = S['a0']; a1 = a0 - S['wb']
    V.mots(C, S, m, 'cote', -.04, .832, .145); V.drapeau(C, S, m, (-.70, .715), .205)
    V.coin(C, S, m, 'cote', [(a0 - .52, .985), (a0 + .02, 1.005), (a0 + .40, .905), (a0 + .32, .80), (a0 - .02, .845), (a0 - .30, .770)], V.BP)
    V.coin(C, S, m, 'cote', [(-.80, .985), (-1.36, .985), (-1.86, .80), (-1.80, .62), (-1.62, .76), (-1.42, .822), (-1.14, .800), (-.96, .71)], V.RP)
    V.mots(C, S, m, 'arriere', -.05, .895, .078, col2=V.GF); V.drapeau(C, S, m, (.27, .810), .125, False)
    V.coin(C, S, m, 'arriere', [(-.70, .945), (-.46, .945), (-.70, .82)], V.BP, .007, lod=1); V.coin(C, S, m, 'arriere', [(.46, .945), (.70, .945), (.70, .82)], V.RP, .007, lod=1)
    V.texte(C, S, m, 'arriere', '17', -.50, .735, .075, V.BP, lod=1, st='large'); V.carres(C, S, m, .592, -.56, .16, .046)
    V.rampe(C, S, -.05, 1.16); V.dome(C, -1.30, 1.63, 0, (.35, .36, .38), .045, .09, False)
def police_pn(c): return dict(brigade(c), marquage=_polT)
def _smur(m, S): V.bande(m, 18, lambda Q: np.minimum(Q[:, 1] - .56, .80 - Q[:, 1])); V.damier(m, 19, .56, 2, .12, -2.4, 2.4)
def _smurT(C, S, m): V.texte(C, S, m, 'cote', 'SAMU', .22, .880, .105, V.BL); V.texte(C, S, m, 'arriere', 'SMUR', 0, .745, .085, V.BL); V.texte(C, S, m, 'avant', 'SMUR', 0, .860, .060, V.BL); V.rampe(C, S, -.10)
def smur_vl(c): return dict(meridien(c), livree=_smur, marquage=_smurT, couleurs={18: ('det', V.JA), 19: ('det', V.VE)}, antenne=(-1.2, 1.53))

def _van(z=(), txt=(), pl=None, chev=None, dam=None, extra=None):
    """bandes [(zone, y0, y1)], textes [(face, texte, x, y, h, couleur)]"""
    def L(m, S):
        if chev: V.chevrons(m, 30, 31, *chev)
        for k, a, b in z: V.bande(m, k, lambda Q: np.minimum(np.minimum(Q[:, 1] - a, b - Q[:, 1]), S['a0'] + .52 - Q[:, 0]))
        if dam: V.damier(m, 19, *dam)
        if pl: pl(m, S)
    def T(C, S, m):
        for t in txt: V.texte(C, S, m, *t)
        if extra: extra(C, S, m)
    return dict(livree=L, marquage=T)
def crs_van(c):
    P = [np.array([(-1.42, y), (-2.02 + k, y), (-2.75 + k, y + .95)]) for y, k in ((.98, 0.), (1.12, .10))]
    def dl(Q, v): 
        d = 9.
        for a, b in zip(v[:-1], v[1:]): e = b - a; r = Q - a; t = np.clip((r @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(r - t[:, None] * e, axis=1))
        return d
    def L(m, S):
        for v in P: V.bande(m, 18, lambda Q: np.minimum(.042 - dl(Q, v), Q[:, 0] + 2.72), mask=lambda m: m.N[:, 2] - .5)
    def T(C, S, m):
        V.mots(C, S, m, 'cote', -.36, 1.035, .185, col2=V.BC2); V.drapeau(C, S, m, (-1.13, .885), .235); V.texte(C, S, m, 'cote', 'CRS', .84, 1.03, .10, V.RP, st='large', lod=1)
        V.texte(C, S, m, 'arriere', 'CRS', -.45, 1.63, .16, V.RP, st='large'); V.mots(C, S, m, 'arriere', -.45, 1.13, .092, col2=V.BC2); V.carres(C, S, m, .815, -.70, .20, .055); V.drapeau(C, S, m, (-.175, 1.03), .150, False)
        for k in (0., .17): V.forme(C, S, m, 'arriere', [(.30 + k, .74), (.385 + k, .74), (.665 + k, 1.48), (.58 + k, 1.48)], (.03, .06, .85))
        y = float(S['roofy'](.55)); V.dome(C, .55, y - .035, .62); V.dome(C, -2.45, float(S['roofy'](-2.4)) - .035, .66); C.add('lensR', c.outw(c.rbox((-2.765, 2.235, 0), (.05, .045, .34), .012, 2)), lod=2)
    return dict(fourgon(c), vitre=1, livree=L, marquage=T, couleurs={18: ('det', (.03, .06, .85))}, antenne=(.1, 2.33))
def samu_umh(c): return dict(fourgon(c), **_van([(18, .72, 1.02)], [('cote', 'SAMU 75', -.42, 1.78, .28, V.BL), ('cote', 'URGENCES', -.42, 1.50, .12, V.BL), ('arriere', 'SAMU', -.42, 1.70, .16, V.BL), ('avant', 'AMBULANCE', 0, 1.13, .07, V.BL)], dam=(.72, 2, .15, -2.85, 2.85), chev=(.60, 1.30, 2, .34), extra=lambda C, S, m: (V.rampe(C, S, .62, 1.35))), couleurs={18: ('det', V.JA), 19: ('det', V.VE), 30: ('det', V.JA), 31: ('det', V.RO)}, antenne=(.1, 2.33))
def patrol_van(c): return dict(fourgon(c), **_van([(18, .74, .98)], [('cote', 'INTERVENTION', -.42, 1.76, .19, V.BL)], chev=(.60, 2.12, 2, .40), extra=lambda C, S, m: V.rampe(C, S, .62, 1.35, (.95, .32, .01))), couleurs={18: ('det', V.BL), 30: ('det', V.BC), 31: ('det', V.RO)}, antenne=(.1, 2.33))
def master_b(c): return fourgon(c)
def livr_bleu(c):
    def P(m, S): V.bande(m, 18, lambda Q: np.minimum(.040 - np.abs(Q[:, 1] - .92 - .34 * c.sm(-.6, .3, Q[:, 0])), .36 - Q[:, 0]))
    return dict(fourgon(c), **_van((), [('cote', 'LIVRAISON', -.42, 1.76, .23, V.BC), ('arriere', 'LIVRAISON', -.42, 1.66, .10, V.BC)], pl=P), couleurs={18: ('det', (.01, .33, .55))})
def livr_expr(c):
    def P(m, S): V.bande(m, 18, lambda Q: -1.25 - Q[:, 0] + (Q[:, 1] - 1.4) * .5, mask=lambda m: np.minimum(m.yinv(m.P[:, 1]) - .42, -m.P[:, 0]))
    return dict(fourgon(c), **_van((), [('cote', 'EXPRESS', -.42, 1.78, .22, V.VE), ('cote', '100 % ELECTRIQUE', -.42, 1.53, .095, V.VE)], pl=P), couleurs={18: ('det', (.02, .30, .09))})
def _pro(b, t1, t2, tel, col, x, y, h, ban, **k): return dict(b, **_van(ban, [('cote', t1, x, y, h, col), ('cote', t2, x, y - h * 1.05, h * .45, col), ('cote', tel, x, y - h * 1.75, h * .42, (.03, .03, .035)), ('arriere', t1, -.42, y, h * .42, col)], **k))
def pro_btp(c): return dict(_pro(fourgon(c), 'TRAVAUX PUBLICS', 'VOIRIE - RESEAUX', '01 00 00 00 00', (.02, .02, .025), -.42, 1.88, .150, [(18, .86, .98)], extra=lambda C, S, m: V.rampe(C, S, .62, .60, (.95, .32, .01))), couleurs={18: ('det', (.02, .02, .025))}, antenne=(.1, 2.33))
def pro_loc(c): return dict(_pro(fourgon(c), 'LOCATION', 'UTILITAIRES 12 M3', '0 800 00 00 00', V.VE, -.42, 1.86, .26, [(18, .84, .98), (19, 1.00, 1.05)]), couleurs={18: ('det', V.VE), 19: ('det', V.JA)})
def pro_demen(c): return dict(_pro(fourgon(c), 'DEMENAGEMENTS', 'GARDE-MEUBLES', '01 00 00 00 00', (.10, .02, .22), -.42, 1.88, .160, [(18, .84, 1.02)]), couleurs={18: ('det', (.10, .02, .22))})
def pro_plomb(c): return dict(_pro(cargo(c), 'PLOMBERIE', 'CHAUFFAGE - SANITAIRE', '01 00 00 00 00', V.BL, -.45, 1.62, .17, [(18, .70, .84), (19, .86, .90)], extra=lambda C, S, m: V.galerie(C, S, -2.10, .25, 'echelle')), couleurs={18: ('det', V.BL), 19: ('det', V.RO)}, antenne=(.60, 1.94))
def pro_elec(c): return dict(_pro(comete(c), 'ELECTRICITE', 'DEPANNAGE 7J/7', '01 00 00 00 00', (.02, .02, .025), -.44, 1.63, .165, [(18, .70, .86), (19, .88, .91)], extra=lambda C, S, m: V.galerie(C, S, -2.10, .25, 'echelle')), couleurs={18: ('det', V.OR), 19: ('det', (.02, .02, .025))}, antenne=(.60, 1.94))
def pro_charge(c): return dict(cargo(c), marquage=lambda C, S, m: V.galerie(C, S, -2.10, .25, 'cartons'), antenne=(.60, 1.94))

# ---------- utilitaires v58 : quatre gabarits réels (6, 10, 14, 17 m3), arrière droit ; les habillages sont peints par le jeu (js/livrees.js)
def _poignees(C, S, m):
    """équipements rapportés : poignées, charnières, marchepied, feux de gabarit, troisième feu stop"""
    c = __import__('cars'); yb = float(S['Yf'](.88)) + .012; x = float(S['fx'](yb)); R = float(S['roofy'](S['xr'] + .3)); A = (.80, .27, .015)
    C.add('det', c.outw(c.rbox((x - .012, yb, .13), (.040, .15, .055), .014, 2)), c.K, w=99.); C.add('det', c.outw(c.rbox((float(S['fx'](.80)) - .010, .80, -.13), (.036, .050, .17), .012, 2)), c.K, w=99.)
    for y in (.74, (.74 + R) / 2 - .06, R - .34): C.add('det', c.outw(c.rbox((float(S['fx'](y)) + .075, y, float(S['fz'](y)) - .024), (.080, .060, .045), .012, 2)), c.K, mirror=True, lod=2)
    C.add('det', c.outw(c.rbox((S['xr'] - .045, .475, 0), (.20, .085, 1.78), .022, 2)), c.K, lod=3); C.add('det', c.outw(c.rbox((S['xr'] - .050, .520, 0), (.15, .008, 1.10), .003, 1)), (.060, .062, .066), lod=2)
    for s in (.66, -.66): C.add('lensR', c.outw(c.rbox((S['xr'] - .143, .475, s), (.012, .040, .13), .005, 1)), lod=2)
    a1 = S['a0'] - S['wb']
    for q in (a1 - .62, a1 + .75, a1 + (S['wb'] / 2) + .25):
        if q < S['xr'] + .12: continue
        p, n = c.surf(m, q, .70); C.add('det', c.outw(c.rbox((q, .70, p[2] + .004), (.095, .036, .016), .006, 1)), A, mirror=True, lod=2)
    C.add('lensR', c.outw(c.rbox((S['xr'] + .015, R - .055, 0), (.03, .030, .30), .008, 1)), lod=2)
def _util(c, b, L, hw, wb, dh, monte=.55, x0=1.02, **k):
    """allonge et rehausse un fourgon : la cabine ne bouge pas, le toit monte derrière le pare-brise"""
    d = (b['xf'] - b['xr']) - L; xr = b['xr'] + d; n = lambda x: x + d if x < -1. else x; h = lambda x: dh * (1 - sm(x0 - monte, x0, x)); up = lambda P: [(n(x), y + float(h(x))) for x, y in P]
    dens = lambda P: sorted([(float(x), float(np.interp(x, *zip(*sorted(P))))) for x in np.linspace(x0 - monte, x0, 7)[1:-1]] + [q for q in P if not x0 - monte < q[0] < x0]) if dh > .3 else P
    e, r = up(dens(b['edge_pts'])), up(dens(b['roof_pts'])); g = [(q[0], q[1] + d, q[2] * k) for q, k in zip(b['g'], (.5, .7, .85, .95))]; bp = b['bp']; m = (bp - .14 + xr + .28) / 2 - .10; a1 = b['a0'] - wb
    return dict(b, xr=xr, hw=hw, wb=wb, edge_pts=e, roof_pts=r, belt_pts=[(n(x), y) for x, y in b['belt_pts']], g=g, pr=(11., 9.), prg=(11., 9.), rsd=(.62, .60, .58, .56), roofline=(b['roofline'][0] - (.35 if dh > .3 else 0), xr + .30), tail=.10, galbe=.25,
        panneaux=None, rail=None, coulisse=m, lisse=1, bow=.006, bowg=.004, ar=c.ar_util, poignee=0, marquage=_poignees, antenne=(.55 - (.4 if dh > .3 else 0), float(np.interp(.55 - (.4 if dh > .3 else 0), *zip(*sorted(r))))), **k)
def u6(c): b = comete(c); return _util(c, b, 5.30, .975, 3.28, .02, plR=.60, feux=(.86, 1.36))
def u10(c): b = fourgon(c); return _util(c, b, 5.55, 1.02, 3.68, .18, plR=.62, feux=(.94, 1.66))
def u14(c): b = fourgon(c); return _util(c, b, 6.20, 1.02, 4.33, .23, plR=.62, feux=(.94, 1.66))
def u17(c): b = fourgon(c); return _util(c, b, 6.85, 1.02, 4.33, .48, monte=.95, x0=1.10, plR=.62, feux=(.94, 1.66))

MODELS = {f.__name__: f for f in (lutece, mistral, aurore, concorde, riviera, atlas, odyssee, furia, cargo, taxi, taxi_b, vtc, auto_ecole, tramontane, meridien, fourgon, comete, brigade, police_pn, smur_vl, crs_van, samu_umh, patrol_van, master_b, livr_bleu, livr_expr, pro_btp, pro_loc, pro_demen, pro_plomb, pro_elec, pro_charge, u6, u10, u14, u17)}
import lyonnais; MODELS.update(lyonnais.MODELS)   # v86 : services lyonnais
import recents; MODELS.update(recents.MODELS)   # v91 : camionnettes récentes

"""v54 — sept voitures jouables au dessin original. Le gabarit (longueur, largeur, hauteur, empattement, porte-à-faux) est celui
d'une voiture européenne courante de la même catégorie (cotes publiées) ; les faces, optiques, calandres et jantes sont propres au jeu.
Chaque modèle a SA signature lumineuse, reprise devant et derrière :
  azur : deux tirets arrondis superposés · garance : éventail de trois traits · onyx : marche d'escalier · tornade : double barre décalée
  foudre : éclair · zephyr : arc · alize : trois plumes inclinées
Aucun logo, aucun nom de marque."""
import numpy as np

# ---------- transformation d'un profil de base vers un gabarit donné
def gabarit(b, L, H, wb, fo, hw, wr, bp=0., cow=0., Y=1.0, **k):
    """b : profil de base ; L, H, wb en mètres ; fo : porte-à-faux avant ; bp / cow : décalage du montant central et du pied de pare-brise ; Y : hauteur de caisse relative"""
    S = dict(b); xf = L / 2; xr = -L / 2; a0 = xf - fo; a1 = a0 - wb; B0 = b['a0'] - b['wb']
    X0 = [b['xr'] - .4, b['xr'], B0, b['bp'], b['cowl'], b['a0'], b['xf'], b['xf'] + .4]; c = a0 - (b['a0'] - b['cowl']) + cow; p = (c + a1) / 2 + (b['bp'] - (b['cowl'] + B0) / 2) + bp
    X1 = [xr - .4, xr, a1, p, c, a0, xf, xf + .4]; fx = lambda x: float(np.interp(x, X0, X1)) if X0[0] < x < X0[-1] else x + (X1[0] - X0[0] if x < 0 else X1[-1] - X0[-1])
    H0 = max(q[1] for q in b['roof_pts']); yb = b['Y'][-1]; h1 = yb * Y
    fy = lambda y: y * Y if y < yb else h1 + (y - yb) * (H - h1) / (H0 - yb)
    pt = lambda L_: [(fx(x), fy(y)) for x, y in L_]; kz = hw / b['hw']; zy = lambda P: [(z if z < 0 else z * kz, fy(y)) for z, y in P]
    S.update(wb=wb, wr=wr, hw=hw, xf=xf, xr=xr, a0=a0, bp=p, cowl=c, Y=tuple(y * Y for y in b['Y']), g=[(fx(q[0]), fx(q[1]), q[2]) for q in b['g']], belt_pts=pt(b['belt_pts']), edge_pts=pt(b['edge_pts']), roof_pts=pt(b['roof_pts']), roofline=(fx(b['roofline'][0]), fx(b['roofline'][1])),
        dlo=tuple(fx(x) for x in b['dlo'][:4]) + ((fx(b['dlo'][4][0]), fy(b['dlo'][4][1])) if b['dlo'][4] else None,), mt=tuple((fx(x), q) for x, q in b['mt']), ws=zy(b['ws']), rw=zy(b['rw']), plF=fy(b['plF']), plR=fy(b['plR']))
    if b.get('bequet'): x, y, w = b['bequet']; S['bequet'] = (fx(x) + .015, fy(y), w * kz * .94)
    if b.get('antenne'): x, y = b['antenne']; S['antenne'] = (fx(x), fy(y))
    S.update(k); return S

# ---------- petites formes
def trait(Q, x0, y0, x1, y1, e):
    """barre à bouts ronds"""
    a = np.array([x0, y0]); d = np.array([x1 - x0, y1 - y0]); r = Q - a; t = np.clip((r @ d) / (d @ d), 0, 1); return e - np.linalg.norm(r - t[:, None] * d, axis=1)
def brise(Q, P, e): return np.max([trait(Q, *a, *b, e) for a, b in zip(P[:-1], P[1:])], axis=0)
def cadre(m, c, P, z, r, face='front', only=(0,)): c.zone(m, face, P, z, r=r, only=only)
def lames(m, c, ys, e=.007, z=14, x1=.9, pente=0.):
    for y in ys: c.zone(m, 'front', lambda Q: np.minimum(e - np.abs(Q[:, 1] - y - Q[:, 0] * pente), x1 - Q[:, 0]), z, only=(7,))
def feu(m, c, f, face='front', z=None): c.zone(m, face, f, z or (5 if face == 'front' else 6), only=(4,) if face == 'front' else (13,))
def lentille(m, c, x, y, r=.024): c.zone(m, 'front', lambda Q: r - np.hypot(Q[:, 0] - x, (Q[:, 1] - y) * 1.15), 15, only=(4,)); c.zone(m, 'front', lambda Q: r * .66 - np.hypot(Q[:, 0] - x, (Q[:, 1] - y) * 1.15), 5, only=(15,))
def echappement(xs, y=.245, rx=.045, ry=.032, dx=.006):
    def f(C, S, m, c):
        for z in xs:
            q = m.P[np.unique(m.F)]; q = q[(np.abs(q[:, 2] - abs(z)) < .05) & (q[:, 0] < S['xr'] + .6) & (np.abs(q[:, 1] - y - .03) < .06)]; x = (q[:, 0].min() if len(q) else S['xr'] + .1) + dx
            t = np.linspace(0, 2 * np.pi, 22, endpoint=False)
            for k, (a, col, mat) in enumerate(((1., None, 'bright'), (.80, (.004, .004, .004), 'det'))):
                n = len(t); o = np.stack([np.full(n, x - .035 + k * .006), y + ry * a * np.sin(t), z + rx * a * np.cos(t)], 1); i = o + [.10, 0, 0]
                if k == 0: P = np.vstack([o, i]); F = np.array([[j, (j + 1) % n, n + j] for j in range(n)] + [[(j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)])
                else: P = np.vstack([[[x - .029, y, z]], o]); F = np.array([[0, 1 + j, 1 + (j + 1) % n] for j in range(n)])
                C.add(mat, c.outw(c.smooth(P, F, 50)) if k == 0 else fond(c.smooth(P, F, 50)), col, mirror=True, lod=2)
    return f
def fond(q): return q if q[1][:, 0].mean() < 0 else (q[0], -q[1], q[2][:, ::-1])

# ---------- faces avant
def av_azur(m, S):
    import cars as c
    P = [(.47, .615), (.455, .690), (.56, .738), (.90, .782), (1.00, .760), (.985, .690), (.88, .628)]; cadre(m, c, P, 4, .032)
    for y, a, b in ((.655, .515, .80), (.700, .515, .90)): feu(m, c, lambda Q: trait(Q, a, y, b, y + (b - a) * .13, .0085))
    lentille(m, c, .885, .690, .026)
    cadre(m, c, [(-1, .665), (.36, .670), (.40, .688), (.36, .704), (-1, .700)], 7, .012)
    cadre(m, c, [(-1, .305), (.54, .305), (.63, .345), (.60, .455), (.50, .505), (-1, .515)], 7, .035); lames(m, c, (.345, .385, .425, .465), .0075, x1=.70)
    cadre(m, c, [(.775, .355), (.865, .365), (.875, .470), (.80, .465)], 7, .022); feu(m, c, lambda Q: trait(Q, .822, .385, .832, .440, .009), z=5); c.zone(m, 'front', lambda Q: trait(Q, .822, .385, .832, .440, .009), 5, only=(7,)); c.bouclier(m, .272)

def av_garance(m, S):
    import cars as c
    P = [(.44, .640), (.46, .708), (.76, .752), (1.07, .792), (1.10, .764), (1.02, .690), (.84, .630), (.60, .622)]; cadre(m, c, P, 4, .012)
    for i, x in enumerate((.885, .940, .995)): feu(m, c, lambda Q: trait(Q, x - .045, .652 + i * .012, x + .010 + i * .014, .738 + i * .010, .0065))
    lentille(m, c, .555, .672, .024); lentille(m, c, .650, .682, .024); lentille(m, c, .745, .692, .024)
    c.zone(m, 'front', lambda Q: np.minimum(.0055 - np.abs(Q[:, 1] - .612 + np.clip(Q[:, 0] - .3, 0, 9) * .02), .98 - Q[:, 0]), 8)
    cadre(m, c, [(-1, .632), (.40, .634), (.425, .690), (-1, .682)], 7, .010); lames(m, c, (.648, .665), .0040, 15, .40)
    cadre(m, c, [(-1, .300), (.66, .300), (.74, .350), (.70, .425), (.42, .470), (-1, .478)], 7, .018); lames(m, c, (.335, .372, .409, .446), .0075, x1=.80); c.bouclier(m, .272)
    cadre(m, c, [(.86, .335), (.98, .350), (1.00, .490), (.92, .480)], 7, .012); c.zone(m, 'front', lambda Q: seg2(Q, .420, .006, .90, .975), 15, only=(7,))
seg2 = lambda Q, y, h, a, b: np.minimum(h - np.abs(Q[:, 1] - y), np.minimum(Q[:, 0] - a, b - Q[:, 0]))

def av_onyx(m, S):
    import cars as c
    P = [(.50, .640), (.47, .690), (.74, .734), (1.06, .776), (1.10, .756), (1.00, .690), (.80, .652)]; cadre(m, c, P, 4, .007)
    feu(m, c, lambda Q: brise(Q, [(.525, .664), (.68, .680), (.70, .706), (.86, .724), (.88, .742), (1.02, .757)], .0062)); c.modules(m, (.735, .800, .865), .672, .024, .048)
    G = [(-1, .455), (.52, .455), (.60, .505), (.56, .590), (-1, .605)]; cadre(m, c, G, 7, .030)
    for r in range(4):
        for k in range(15): x = .020 + k * .040 + (r % 2) * .020; y = .482 + r * .033; c.zone(m, 'front', lambda Q: np.minimum(.0105 - np.hypot((Q[:, 0] - x) * .7, Q[:, 1] - y), c.sd_poly(Q, G, .03) - .012), 14 if (r + k) % 2 else 15, only=(7,))
    c.zone(m, 'front', lambda Q: np.minimum(.0050 - np.abs(c.sd_poly(Q, G, .030) - .006), Q[:, 1] - .30), 15, only=(7,))
    cadre(m, c, [(-1, .305), (.50, .305), (.55, .345), (.52, .390), (-1, .395)], 7, .012); lames(m, c, (.350,), .008)
    cadre(m, c, [(.68, .310), (.93, .335), (.97, .545), (.88, .520), (.72, .400)], 7, .014); c.zone(m, 'front', lambda Q: brise(Q, [(.72, .345), (.86, .400), (.92, .500)], .0065), 14, only=(7,)); c.bouclier(m, .272)

def av_tornade(m, S):
    import cars as c
    P = [(.50, .628), (.49, .708), (.80, .742), (1.05, .772), (1.08, .742), (1.02, .668), (.88, .632)]; cadre(m, c, P, 4, .016)
    feu(m, c, lambda Q: trait(Q, .530, .688, .800, .720, .0080)); feu(m, c, lambda Q: trait(Q, .700, .656, .985, .690, .0080)); lentille(m, c, .600, .657, .021); lentille(m, c, .905, .722, .021)
    G = [(-1, .565), (.40, .570), (.455, .610), (.44, .690), (-1, .698)]; cadre(m, c, G, 7, .022); lames(m, c, (.592, .618, .644, .670), .0045, 15, .50)
    cadre(m, c, [(-1, .295), (.42, .295), (.56, .345), (.52, .440), (-1, .455)], 7, .015); lames(m, c, (.335, .378, .421), .0080, x1=.70)
    cadre(m, c, [(.68, .300), (.96, .325), (.99, .400), (.86, .520), (.78, .500)], 7, .014)
    for i in range(3): c.zone(m, 'front', lambda Q: trait(Q, .755 + i * .055, .345 + i * .006, .800 + i * .055, .455 - i * .020, .0065), 14, only=(7,))
    c.bouclier(m, .270)

def av_foudre(m, S):
    import cars as c
    P = [(.50, .636), (.49, .712), (.76, .752), (1.04, .794), (1.09, .770), (1.04, .690), (.86, .640)]; cadre(m, c, P, 4, .014)
    feu(m, c, lambda Q: brise(Q, [(.530, .698), (.760, .728), (.735, .694), (1.015, .744)], .0072)); lentille(m, c, .625, .668, .024); lentille(m, c, .880, .684, .022)
    G = [(-1, .480), (.44, .480), (.53, .560), (.45, .672), (-1, .690)]; cadre(m, c, G, 7, .012)
    for y in (.520, .580, .640): c.zone(m, 'front', lambda Q: np.minimum(.0115 - np.abs(Q[:, 1] - y + Q[:, 0] * .030), c.sd_poly(Q, G, .012) - .004), 14, only=(7,)); c.zone(m, 'front', lambda Q: np.minimum(.0028 - np.abs(Q[:, 1] - y - .006 + Q[:, 0] * .030), c.sd_poly(Q, G, .012) - .004), 15, only=(14,))
    cadre(m, c, [(-1, .285), (.50, .285), (.58, .330), (.54, .425), (-1, .425)], 7, .012); lames(m, c, (.325, .372), .009, x1=.70)
    cadre(m, c, [(.645, .290), (.98, .315), (1.04, .500), (.94, .560), (.70, .455)], 7, .016)
    for y in (.360, .430): c.zone(m, 'front', lambda Q: np.minimum(.0095 - np.abs(Q[:, 1] - y - (Q[:, 0] - .8) * .22), .3 + 0 * Q[:, 0]), 14, only=(7,))
    c.bouclier(m, .262)

def av_zephyr(m, S):
    import cars as c
    P = [(.46, .622), (.45, .690), (.70, .738), (.98, .776), (1.07, .764), (1.06, .706), (.92, .640), (.70, .612)]; cadre(m, c, P, 4, .026)
    ar = [(.500 + .52 * t, .672 + .072 * np.sin(np.pi * t * .5) + .012 * t) for t in np.linspace(0, 1, 9)]; feu(m, c, lambda Q: brise(Q, ar, .0068)); lentille(m, c, .600, .656, .025); lentille(m, c, .715, .670, .028)
    cadre(m, c, [(-1, .632), (.40, .634), (.42, .660), (.40, .676), (-1, .672)], 10, .010)
    G = [(-1, .310), (.58, .310), (.74, .350), (.80, .430), (.70, .480), (-1, .492)]; cadre(m, c, G, 7, .030)
    for i in range(5): y = .343 + i * .034; c.zone(m, 'front', lambda Q: np.minimum(.0052 - np.abs(Q[:, 1] - y - .012 * np.sin(Q[:, 0] * 9.5)), .9 - Q[:, 0]), 14, only=(7,))
    cadre(m, c, [(.90, .380), (.985, .392), (.985, .418), (.90, .408)], 7, .010); c.zone(m, 'front', lambda Q: trait(Q, .915, .394, .970, .403, .0065), 5, only=(7,)); c.bouclier(m, .285)

def av_alize(m, S):
    import cars as c
    P = [(.44, .672), (.455, .712), (.78, .752), (1.10, .800), (1.13, .776), (1.02, .714), (.80, .672)]; cadre(m, c, P, 4, .008)
    for i in range(3): feu(m, c, lambda Q: trait(Q, .800 + i * .082, .690 + i * .012, .862 + i * .082, .735 + i * .011, .0062))
    c.modules(m, (.520, .600, .680), .680, .028, .058)
    cadre(m, c, [(-1, .640), (.39, .650), (.42, .690), (-1, .680)], 7, .008); lames(m, c, (.660,), .0035, 15, .40, .02)
    G = [(-1, .300), (.40, .300), (.86, .385), (.90, .430), (.56, .440), (.34, .545), (-1, .560)]; cadre(m, c, G, 7, .020)
    for i in range(5): y = .340 + i * .046; c.zone(m, 'front', lambda Q: np.minimum(.0075 - np.abs(Q[:, 1] - y - np.clip(Q[:, 0] - .25, 0, 9) * .16), c.sd_poly(Q, G, .02) - .006), 14, only=(7,))
    c.zone(m, 'front', lambda Q: trait(Q, .640, .402, .800, .413, .0085), 5, only=(7,)); c.bouclier(m, .272)

# ---------- faces arrière (même signature)
def bas(m, c, y=.42, diff=True, **k):
    c.bas_ar(m, y)
    if diff: c.zone(m, 'rear', [(-1, .275), (.40, .275), (.45, .345), (-1, .345)], 14, only=(2,), r=.010)
def ar_azur(m, S):
    import cars as c
    tl = [(.60, .745), (.585, .885), (.78, .912), (1.06, .900), (1.08, .820), (.92, .745)]; cadre(m, c, tl, 13, .035, 'rear')
    for y, b in ((.790, .92), (.846, 1.02)): feu(m, c, lambda Q: trait(Q, .650, y, b, y + .008, .0140), 'rear')
    c.zone(m, 'rear', lambda Q: c.seg(Q, .815, .0065, -1, .575), 10); bas(m, c, .415); c.hayon(m, .56, .60, .80)
def ar_garance(m, S):
    import cars as c
    tl = [(.42, .795), (.42, .845), (.78, .895), (1.13, .900), (1.17, .855), (1.02, .800), (.72, .775)]; cadre(m, c, tl, 13, .012, 'rear')
    for i, x in enumerate((.90, .965, 1.03)): feu(m, c, lambda Q: trait(Q, x - .05, .800 + i * .010, x + .012 + i * .008, .872 + i * .004, .0110), 'rear')
    feu(m, c, lambda Q: trait(Q, .460, .820, .800, .838, .0090), 'rear'); c.zone(m, 'rear', lambda Q: c.seg(Q, .822, .0050, -1, .40), 8); bas(m, c, .43); c.hayon(m, .60, .60, .78)
def ar_onyx(m, S):
    import cars as c
    tl = [(.52, .790), (.50, .875), (.80, .905), (1.12, .900), (1.17, .860), (1.05, .800), (.78, .785)]; cadre(m, c, tl, 13, .008, 'rear')
    feu(m, c, lambda Q: brise(Q, [(.545, .812), (.71, .814), (.735, .845), (.90, .848), (.925, .876), (1.10, .874)], .0115), 'rear'); feu(m, c, lambda Q: trait(Q, .790, .808, 1.02, .816, .0060), 'rear')
    bas(m, c, .435); c.zone(m, 'rear', [(.66, .300), (.92, .312), (.92, .372), (.68, .360)], 15, only=(2,), r=.012); c.zone(m, 'rear', [(.675, .310), (.908, .321), (.908, .362), (.692, .351)], 7, only=(15,), r=.010); c.hayon(m, .59, .62, .78)
def ar_tornade(m, S):
    import cars as c
    tl = [(.52, .765), (.50, .868), (.80, .892), (1.12, .885), (1.16, .840), (1.06, .775), (.80, .760)]; cadre(m, c, tl, 13, .014, 'rear')
    feu(m, c, lambda Q: trait(Q, .545, .846, .880, .858, .0125), 'rear'); feu(m, c, lambda Q: trait(Q, .730, .800, 1.080, .816, .0125), 'rear')
    c.zone(m, 'rear', lambda Q: c.seg(Q, .700, .0055, -1, .56), 10); bas(m, c, .43); c.hayon(m, .59, .62, .76)
def ar_foudre(m, S):
    import cars as c
    tl = [(.42, .792), (.40, .868), (.80, .892), (1.14, .885), (1.18, .840), (.96, .790)]; cadre(m, c, tl, 13, .012, 'rear')
    feu(m, c, lambda Q: brise(Q, [(.450, .852), (.800, .868), (.775, .818), (1.120, .846)], .0110), 'rear'); c.zone(m, 'rear', lambda Q: c.seg(Q, .826, .0045, -1, .395), 8)
    bas(m, c, .45); c.zone(m, 'rear', [(.86, .30), (1.02, .33), (1.04, .43), (.98, .42)], 14, only=(2,), r=.008)
    for x in (.08, .20, .32): c.zone(m, 'rear', lambda Q: np.minimum(.0085 - np.abs(Q[:, 0] - x), .045 - np.abs(Q[:, 1] - .305)), 10, only=(14,))
    c.hayon(m, .57, .64, .78)
def ar_zephyr(m, S):
    import cars as c
    tl = [(.54, .752), (.525, .850), (.74, .895), (1.04, .895), (1.12, .845), (1.04, .765), (.80, .738)]; cadre(m, c, tl, 13, .028, 'rear')
    ar = [(.570 + .47 * t, .800 + .066 * np.sin(np.pi * t * .55)) for t in np.linspace(0, 1, 9)]; feu(m, c, lambda Q: brise(Q, ar, .0135), 'rear'); feu(m, c, lambda Q: trait(Q, .640, .772, .930, .784, .0065), 'rear')
    bas(m, c, .41, False); c.zone(m, 'rear', lambda Q: c.seg(Q, .335, .0050, -1, .86), 15, only=(2,)); c.hayon(m, .56, .60, .77)
def ar_alize(m, S):
    import cars as c
    tl = [(.44, .812), (.45, .862), (.80, .905), (1.14, .920), (1.18, .888), (1.00, .812), (.76, .790)]; cadre(m, c, tl, 13, .008, 'rear')
    # ligne haute continue, cinq touches courtes suspendues dessous
    feu(m, c, lambda Q: brise(Q, [(.490, .858), (.80, .884), (1.125, .902)], .0080), 'rear')
    for i in range(5): feu(m, c, lambda Q: trait(Q, .640 + i * .092, .822 + i * .005, .690 + i * .092, .826 + i * .005, .0105), 'rear')
    bas(m, c, .45); c.zone(m, 'rear', [(.84, .32), (1.00, .35), (1.02, .55), (.96, .54)], 7, r=.010); c.hayon(m, .60, .62, .785)

# ---------- modèles
def _x(*f):
    def g(C, S, m):
        import cars as c
        for q in f: q(C, S, m, c)
    return g
def azur(c, M): return gabarit(M.lutece(c), 4.050, 1.440, 2.583, .850, .8855, .318, plF=.535, plR=.535, av=av_azur, ar=ar_azur, pf=(2.9, 2.6), pr=(3.0, 3.1), nose=.85, flank=dict(creux=.020, aile=.021, yl=.41, sl=.05, yc=.750, sc=.020, ar=.009), jante=dict(n=5, w=.062, twin=0, evase=.20, courbe=0), rim=.232, tw=.210, bqm=('paint', None))
def garance(c, M): return gabarit(M.aurore(c), 4.359, 1.447, 2.669, .915, .886, .325, Y=1.01, av=av_garance, ar=ar_garance, pf=(2.75, 2.35), pr=(2.9, 2.8), flank=dict(creux=.020, aile=.024, yl=.43, sl=.06, ar=.013, yc=.740, sc=.030), jante=dict(n=5, w=.034, twin=.17, evase=.30, courbe=.06), rim=.240, tw=.215, jonc=1)
def onyx(c, M):
    S = gabarit(M.aurore(c), 4.343, 1.430, 2.636, .900, .8795, .322, bp=.02, av=av_onyx, ar=ar_onyx, pf=(3.0, 2.6), pr=(3.2, 3.2), flank=dict(creux=.017, aile=.029, yl=.40, sl=.03, ar=.016, yc=.755, sc=.012), jante=dict(n=10, w=.026, twin=0, evase=.05), rim=.246, tw=.225, jonc=1); x, y = S['dlo'][4]; S['dlo'] = S['dlo'][:4] + ((x - .03, y + .025),); return S
def tornade(c, M): return gabarit(M.aurore(c), 4.319, 1.434, 2.670, .835, .8755, .322, bp=-.03, cow=-.06, av=av_tornade, ar=ar_tornade, pf=(3.0, 2.7), pr=(3.0, 3.0), flank=dict(creux=.023, aile=.026, yl=.42, sl=.09, ar=.015, yc=.735, sc=.050), jante=dict(n=5, w=.030, twin=.24, evase=.10, courbe=0), rim=.246, tw=.225, extra=_x(echappement((-.50,), .318, .050, .036, .062)))
def foudre(c, M): return gabarit(M.concorde(c), 4.756, 1.426, 2.840, .855, .8835, .334, bp=.01, cow=-.10, Y=.985, av=av_foudre, ar=ar_foudre, pr=(3.0, 2.9), pf=(3.0, 2.6), flank=dict(creux=.019, aile=.035, yl=.40, sl=.05, ar=.014, yc=.745, sc=.030, bosse=.016), jante=dict(n=5, w=.036, twin=.12, evase=.10, courbe=0), rim=.258, tw=.250, garde=.036, voie=.034, jonc=0, becquet=1, retro=('det', c.K), extra=_x(echappement((-.665, -.555), .316, .046, .036, .066), levre))
def zephyr(c, M): return gabarit(M.lutece(c), 4.284, 1.456, 2.619, .880, .8805, .318, bp=-.02, Y=.975, plF=.545, plR=.545, av=av_zephyr, ar=ar_zephyr, pf=(2.9, 2.7), pr=(3.3, 3.5), nose=.8, tail=.8, flank=dict(creux=.015, aile=.019, yl=.40, sl=.02, ar=.012, yc=.772, sc=.004), jante=dict(n=7, w=.042, twin=0, evase=.10), rim=.238, tw=.215)
def alize(c, M):
    S = gabarit(M.aurore(c), 4.370, 1.435, 2.640, .935, .868, .322, Y=.985, av=av_alize, ar=ar_alize, pf=(2.65, 2.25), pr=(2.8, 2.6), flank=dict(creux=.023, aile=.027, yl=.41, sl=.10, ar=.012, yc=.715, sc=.060), jante=dict(n=5, w=.030, twin=.15, evase=.35, courbe=.16), rim=.242, tw=.220, toit=10, bqm=('det', c.K), retro=('det', c.K)); return S

def levre(C, S, m, c):
    """petit becquet de coffre"""
    x = S['xr'] + .155; y = float(S['belt'](x)) - .012; sp = lambda P: np.stack([P[:, 0] + .16 * (P[:, 2] / .62) ** 2, P[:, 1] - .030 * (P[:, 2] / .62) ** 2 - .18 * P[:, 0], P[:, 2]], 1); C.add('det', c.outw(c.rbox((x, y + .022, 0), (.10, .022, 1.16), .008, 2, None, sp)), c.K, lod=2)

MODELES = dict(azur=azur, garance=garance, onyx=onyx, tornade=tornade, foudre=foudre, zephyr=zephyr, alize=alize)
COTES = dict(azur=(4.050, 1.798, 1.440, 2.583), garance=(4.359, 1.814, 1.447, 2.669), onyx=(4.343, 1.816, 1.430, 2.636), tornade=(4.319, 1.799, 1.434, 2.670), foudre=(4.756, 1.839, 1.426, 2.840), zephyr=(4.284, 1.789, 1.456, 2.619), alize=(4.370, 1.790, 1.435, 2.640))

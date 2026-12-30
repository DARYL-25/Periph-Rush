# tabliers des ponts (contours en coordonnées locales x,z) relevés sur l'orthophoto
import numpy as np
V1=[[(1820,4690),(1815.2,4670),(1813.4,4650),(1812.6,4620),(1812.5,4600),(1814.2,4575)],[(1833.6,4688),(1832,4670),(1831,4650),(1830.2,4620),(1830.2,4600),(1831.2,4576)]]
V2=[[(1763.5,4679.5),(1771,4660),(1783.2,4630),(1795.2,4600),(1806,4572.5)],[(1772,4682.5),(1779.4,4660),(1791.4,4630),(1803.2,4600),(1813.5,4576)]]
V3=[[(1636.6,2428.6),(1645,2435.6),(1655,2440.8),(1668,2445),(1685,2447),(1700,2446.4),(1707,2445)],[(1633,2441),(1645,2449.8),(1655,2455),(1665,2458.2),(1680,2460.6),(1695,2459.8),(1709,2456.2)]]
from shapely.geometry import Polygon
from shapely import contains_xy
def _sl(P):
    from ortho import AX,frame; o=[]
    for s,l in P: X,Z,a,b=[float(v[0]) for v in frame('G',np.array([float(s)]))]; o.append((X-b*l,Z+a*l))
    return o
def v4(): return [_sl([(8670.2,l) for l in(-34,-20,0,20,34)]),_sl([(8680.8,l) for l in(-34,-20,0,20,34)])]
def v5(): return [_sl([(9567.2,-32),(9564.6,-10),(9562.6,8),(9560,30)]),_sl([(9583.2,-32),(9580.4,-10),(9578.2,8),(9575.4,30)])]
def a7(T,a,b,cote):
    k=np.arange(a,b+.1,2.); i=k.astype(int)
    import releve as R
    if cote=='S':
        L=np.minimum(R.I(R.BL,k),.62)-.5; D=T['BR'][i]+.95
    else: L=T['NO'][i]-2.5; D=T['NI'][i]+1.2
    return [_sl(zip(k,L)),_sl(zip(k,D))]
def polyg(E): return Polygon(E[0]+E[1][::-1]).buffer(0)
def masque_tabliers(x,z,c):
    from sols import T
    m=np.zeros(x.shape,bool); L=[]
    if 71<=c<=78: L+=[a7(T,7180,7246,'S'),a7(T,7180,7246,'N'),V1,V2]
    if 72<=c<=78:
        pass
    if c in(98,99,100): L.append(V3)
    if c in(86,87): L.append(v4())
    if c in(95,96): L.append(v5())
    for E in L: m|=contains_xy(polyg(E).buffer(.4),x,z)
    return m

# pied des murs de soutènement (abscisse, latéral) : devant eux le sol est au niveau de la chaussée
import numpy as np
WR=[[(23690,10.3),(23800,10.25)],[(24424,13.9),(24440,13.9),(24900,13.7)]]
WL=[[(23688,-9),(23790,-9.3)],[(24452,-9),(24900,-8.6)]]
def pied(W,s):
    s=np.asarray(s,float); o=np.full(s.shape,np.nan)
    for w in W: a=np.array(w); k=(s>=a[0,0])&(s<=a[-1,0]); o[k]=np.interp(s[k],a[:,0],a[:,1])
    return o

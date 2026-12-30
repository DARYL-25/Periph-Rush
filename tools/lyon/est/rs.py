from fac9 import *
_X,_Z,_tx,_tz=frame(G,np.arange(320,1710,.5))
def vraiS(c): k=int(np.argmin((_X-c[0])**2+(_Z-c[2])**2)); d=((c[0]-_X[k])*-_tz[k]+(c[2]-_Z[k])*_tx[k]); return 320+k*.5,float(d)
if __name__=='__main__':
    for i,o in enumerate(Q):
        if o['id'] in P: s,l=vraiS(P[o['id']][0]); print(i,round(o['s']),'->',s,round(l,1),'ds',round(s-o['s'],1),end=' | ')

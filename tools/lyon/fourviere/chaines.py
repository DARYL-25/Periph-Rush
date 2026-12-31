import json,numpy as np
from tab9 import G
from ortho import frame
R=json.load(open('/home/claude/lyon9/routes.json'))
C=[]
for f in R:
    c=np.array(f['geometry']['coordinates']); C.append(np.c_[c[:,0]-841700,6516900-c[:,1],c[:,2]-165])
def sl0(p,a=30900,b=33500):
    s=np.arange(a,b); d=np.hypot(G[1][s]-p[0],G[2][s]-p[1]); i=s[d.argmin()]; X,Z,tx,tz=frame(G,np.array([float(i)])); return int(i),round(float(-(p[0]-X[0])*tz[0]+(p[1]-Z[0])*tx[0]),1)
def suivre(n,L,sens=1,evite=()):
    p=C[n] if sens>0 else C[n][::-1]; ids=[n]; tot=lambda q:np.hypot(*np.diff(q[:,:2],axis=0).T).sum()
    while tot(p)<L:
        e=p[-1]; d=p[-1,:2]-p[-2,:2]; d/=np.hypot(*d); o=[]
        for i,c in enumerate(C):
            if i in ids or i in evite: continue
            for q in(c,c[::-1]):
                if np.hypot(*(q[0,:2]-e[:2]))<.6: v=q[1,:2]-q[0,:2]; o.append((float(v@d/np.hypot(*v)),i,q))
        if not o: break
        k,i,q=max(o,key=lambda t:t[0]); 
        if k<.3: break
        p=np.r_[p,q[1:]]; ids.append(i)
    return p,ids
if __name__=='__main__':
    for n in(6288,6290,6302,6303,6307,6312,6345,6258,6289,6287,6325,6342,6293,6228,6291,6301,6308,6314):
        print(n,'deb',sl0(C[n][0]),'fin',sl0(C[n][-1]),R[n]['properties']['sens_de_circulation'],R[n]['properties']['nombre_de_voies'],R[n]['properties']['cpx_numero'],R[n]['properties']['position_par_rapport_au_sol'],C[n][0].round(1),C[n][-1].round(1))
    for n,a in((6288,-1),(6289,1),(6302,1),(6303,1),(6303,-1),(6307,1),(6312,1),(6345,-1)): p,i=suivre(n,700,a); print(n,a,i,sl0(p[-1]))

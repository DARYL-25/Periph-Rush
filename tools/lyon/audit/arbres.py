# arbres dont le tronc tombe dans une voie de circulation : retirés
import json,re,numpy as np,sys
J='/home/claude/periph-rush/js/'; F=None
import glob
for f in glob.glob(J+'*.js'):
    t=open(f).read()
    if re.search(r'export const LY_ARBRES = \[',t): F=f; break
m=re.search(r'LY_ARBRES = (\[.*?\]);',t,re.S); A=np.array(json.loads(m[1])).reshape(-1,7); raw=m[1]
G=np.array(json.load(open('/home/claude/l84/geom.json'))); S=np.arange(len(G)); h=np.unwrap(G[:,2]); s,l=A[:,0],A[:,1]
x,y,z=A[:,1],A[:,2],A[:,3]; I=np.array([np.hypot(G[:,0]-a,G[:,1]-b).argmin() if 1 else 0 for a,b in zip(x,z)]); s=I.astype(float); l=-(x-G[I,0])*np.cos(h[I])+(z-G[I,1])*np.sin(h[I])
tf=open(J+'lyon-files-data.js').read(); i=tf.index('LY_CHEMINS = ')+13; CH=json.loads(tf[i:tf.index(';\n',i)]); tb=open(J+'lyon-branches-data.js').read(); ib=tb.index('LY_BRANCHES = ')+14; BR=json.loads(tb[ib:tb.index(';',ib)])
from scipy.spatial import cKDTree
I0=I; bad=np.zeros(len(A),bool)
def ligne(P,n,r=1.75):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; u=np.arange(0,d[-1],.5); Q=np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1]),np.interp(u,d,P[:,2])]; D,I=cKDTree(Q[:,:2]).query(np.c_[x,z]); k=(D<r)&(abs(Q[I,2]-y)<2.5); 
    if k.any(): print(n,[(int(a),round(b,1),round(c,2)) for a,b,c in zip(s[k],l[k],D[k])])
    global bad; bad|=k
for k,a in CH.items(): p=np.cumsum(np.array(a).reshape(-1,3),0)/100.; ligne(p[:,[0,2,1]],k)
for b in BR: P=np.array(b['P']).reshape(-1,3); ligne(P,b['nom'],1.75 if b['n']==1 else 3.4)
sys.path.insert(0,'/home/claude/l84'); from marques import LI,voies
e=np.array([np.interp(q,5+10*np.arange(LI.shape[1]),LI[min(4,voies(q))]) for q in s]); k=(l>-.2)&(l<e+.45)&(abs(y-G[I0,3])<2.5); print('voies',[(int(a),round(b,1)) for a,b in zip(s[k],l[k])]); bad|=k
print(len(A),bad.sum(),F)
if len(sys.argv)>1:
    n=raw.strip('[]').split(','); q=[','.join(n[7*i:7*i+7]) for i in range(len(A)) if not bad[i]]; open(F,'w').write(t.replace(raw,'['+','.join(q)+']'))

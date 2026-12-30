# musée des Confluences : facettes planes retrouvées dans le photomaillage (approximation par plans), arêtes vives
from passe2 import *; import pickle as pk, scipy.sparse as sp, heapq, sys
from scipy.sparse.csgraph import connected_components
def brut():
    f='/tmp/mus.npz'
    if os.path.exists(f): z=np.load(f); return z['v'],z['i'],z['c']
    Zm=pk.load(open(D+'musee.pkl','rb')); x0,z0,x1,z1=Zm.bounds; BB=bornes(); F=[f for f,l,d in PARTS if l==3 and BB[f][0]<x1 and BB[f][2]>x0 and BB[f][1]<z1 and BB[f][3]>z0]; V=[];I=[];C=[];k=0
    for f in F:
        for q in load(f):
            v=q['v'].copy(); v[:,1]-=H0+GEO; c=v[q['i']].mean(1); s,l=sl(c[:,0],c[:,2]); i=np.clip(s.astype(int),0,3300); h=c[:,1]-sol(c[:,0],c[:,2]); m=contains_xy(Zm,c[:,0],c[:,2])&(c[:,1]>1.2)&(h>.5)&(l<T['NO'][i]-3)
            col=np.zeros((len(v),3),np.uint8)
            if 'uv' in q and q.get('img') is not None: im=cv2.imdecode(np.frombuffer(q['img'],np.uint8),1); H,W=im.shape[:2]; uv=q['uv']; col=im[np.clip((uv[:,1]*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1)][:,:3]
            V.append(v);I.append(q['i'][m]+k);C.append(col);k+=len(v)
    f='/tmp/mus.npz'; v=np.concatenate(V);i=np.concatenate(I);c=np.concatenate(C); u,inv=np.unique(np.round(v/.02).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); vv=np.zeros((len(u),3));vv[inv]=v;cc=np.zeros((len(u),3),np.uint8);cc[inv]=c; i=inv[i]; i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]; used=np.unique(i); mp=np.full(len(vv),-1);mp[used]=np.arange(len(used)); np.savez(f,v=vv[used],i=mp[i],c=cc[used]); return vv[used],mp[i],cc[used]
if __name__=='__main__':
    q=load([f for f,l,d in PARTS if l==3][0])[0]; print({k:getattr(x,'shape',type(x)) for k,x in q.items()})
    v,i,c=brut(); print(v.shape,i.shape,v.min(0),v.max(0)); s,l=sl(v[:,0],v[:,2]); print('s',s.min(),s.max(),'l',l.min(),l.max())
    import cv2
    # vue de dessus et élévation côté M7, colorées
    def im(a,b,d,r,f):
        a0,b0=a.min(),b.min(); W=int((a.max()-a0)/r)+2;H=int((b.max()-b0)/r)+2; o=np.zeros((H,W,3),np.uint8)+30; od=np.argsort(d); px=((a-a0)/r).astype(int);py=H-1-((b-b0)/r).astype(int); o[py[od],px[od]]=c[od]; o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((3,3))); cv2.imwrite(f,o); print(f,o.shape,a0,b0)
    im(s,v[:,1],l,.12,'/tmp/m1.png'); im(s,-l,v[:,1],.12,'/tmp/m2.png')

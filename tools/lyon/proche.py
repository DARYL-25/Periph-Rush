from bake import *
BU=unary_union([b.buffer(1.3) for b in BAT if b.is_valid]); 
def pieces(s0,s1,rmax,marge=20):
    a=np.arange(s0-marge,s1+marge+1,10); X,Z,_,_=frame(G,a); P=np.c_[X,X*0,Z]
    from telech import region
    out=[]
    for f,l,D_ in PARTS:
        if D_>rmax+60: continue
        out.append(f)
    return out,P
import functools
@functools.lru_cache(None)
def bornes():
    f=D+'mesh/bornes.json'
    if os.path.exists(f): return json.load(open(f))
    from telech import region,get
    o={}
    for t in sorted({p[0].split('/')[0] for p in PARTS}):
        d=json.load(open(get(t+'/tileset.json')))
        def w(n):
            o[t+'/'+n['content']['uri']]=region(n)
            for k in n.get('children',[]): w(k)
        w(d['root'])
    json.dump(o,open(f,'w')); return o
def choisir(s0,s1,r0,r1):
    B=bornes(); a=np.arange(s0-5,s1+6,10); X,Z,_,_=frame(G,a); o=[]
    for f,l,D_ in PARTS:
        b=B[f]; dx=np.maximum(np.maximum(b[0]-X,X-b[2]),0);dz=np.maximum(np.maximum(b[1]-Z,Z-b[3]),0)
        if np.hypot(dx,dz).min()<r1: o.append(f)
    return o
BATI_SEUL=70   # en deçà de cette distance à l'axe : bâtiments seulement
def tri(M,f,s0,s1,r1,extra=None):
    for q in load(f):
        v=q['v']; v[:,1]-=H0+GEO; c=v[q['i']].mean(1); s,l=sl(c[:,0],c[:,2]); k=(s>=s0)&(s<s1)&(np.abs(l)<r1)
        if not k.any(): continue
        h=c[:,1]-sol(c[:,0],c[:,2]); near=np.abs(l)<BATI_SEUL
        ib=np.zeros(len(c),bool); m=k&near; ib[m]=contains_xy(BU,c[m,0],c[m,2])&(h[m]>-.6)
        # végétation et sol : hors bande proche on garde tout
        k&=np.where(near,ib,True)
        if extra is not None: k&=extra(c,s,l,h)
        M.add(q,k)
if __name__=='__main__':
    t=time.time(); s0,s1=float(sys.argv[1]),float(sys.argv[2]); F=choisir(s0,s1,0,130); print(len(F)); M=Mesh()
    for f in F: tri(M,f,s0,s1,130)
    M.fin(); print('tri',len(M.i),time.time()-t); v,i=simplifie(M.v,M.i,30000); print('simpl',len(i),time.time()-t)
    P,uv,ii,im,_=cuit(M,v,i,2048,14,vis=1); print(im.shape,time.time()-t)
    os.makedirs('/tmp/lyv/c',exist_ok=True); P.astype('<f4').tofile('/tmp/lyv/c/0.v');uv.astype('<f4').tofile('/tmp/lyv/c/0.u');ii.astype('<u4').tofile('/tmp/lyv/c/0.i');cv2.imwrite('/tmp/lyv/c/0.jpg',im,[1,85]);json.dump([True],open('/tmp/lyv/c/l.json','w')); print(os.path.getsize('/tmp/lyv/c/0.jpg'))

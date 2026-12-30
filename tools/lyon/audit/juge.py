# juge : chaque voiture est-elle sur de l'enrobé, à la bonne hauteur, sans traverser d'obstacle ?
import numpy as np,json,sys,glob,os,collections
from numba import njit
LV=sys.argv[1]; S0=float(sys.argv[2]) if len(sys.argv)>2 else 0; S1=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
D=json.load(open(f'poses{LV}.json')); R=[r for r in D['R'] if S0<=r[14]<=S1]
CE=2.
@njit
def grille(T,x0,z0,nx,nz,CE):
    n=len(T); cnt=np.zeros(nx*nz+1,np.int64)
    for pas in range(2):
        if pas==1:
            off=np.cumsum(cnt); idx=np.empty(off[-1],np.int32); cur=np.zeros(nx*nz,np.int64)
            for i in range(nx*nz): cur[i]=off[i]
        for t in range(n):
            a=int((min(T[t,0,0],T[t,1,0],T[t,2,0])-x0)//CE); b=int((max(T[t,0,0],T[t,1,0],T[t,2,0])-x0)//CE); c=int((min(T[t,0,2],T[t,1,2],T[t,2,2])-z0)//CE); d=int((max(T[t,0,2],T[t,1,2],T[t,2,2])-z0)//CE)
            for i in range(max(a,0),min(b,nx-1)+1):
                for j in range(max(c,0),min(d,nz-1)+1):
                    k=j*nx+i
                    if pas==0: cnt[k+1]+=1
                    else: idx[cur[k]]=t; cur[k]+=1
    return off,idx
@njit
def sol(T,C,off,idx,x0,z0,nx,nz,CE,x,z,y,haut):
    i=int((x-x0)//CE); j=int((z-z0)//CE)
    if i<0 or j<0 or i>=nx or j>=nz: return -1,0.
    by=-1e9; bc=-1; ry=-1e9
    for q in range(off[j*nx+i],off[j*nx+i+1]):
        t=idx[q]; c=C[t]
        if c==7: continue
        a,b,d=T[t,0],T[t,1],T[t,2]; den=(b[2]-d[2])*(a[0]-d[0])+(d[0]-b[0])*(a[2]-d[2])
        if abs(den)<1e-7: continue
        u=((b[2]-d[2])*(x-d[0])+(d[0]-b[0])*(z-d[2]))/den; v=((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/den; w=1-u-v
        if u<-1e-3 or v<-1e-3 or w<-1e-3: continue
        h=u*a[1]+v*b[1]+w*d[1]
        if h>y+haut: continue
        if c in(4,5):
            nx_=(b[1]-a[1])*(d[2]-a[2])-(b[2]-a[2])*(d[1]-a[1]); ny_=(b[2]-a[2])*(d[0]-a[0])-(b[0]-a[0])*(d[2]-a[2]); nz_=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
            if abs(ny_)<.95*np.sqrt(nx_*nx_+ny_*ny_+nz_*nz_): continue
            c=1
        if c in(0,1,8): ry=max(ry,h)
        if h>by: by=h; bc=c
    if ry>by-.12 and ry>-1e8: return 1,ry
    return bc,by
@njit
def seg_rect(ax,az,bx,bz,L,W):
    t0=0.;t1=1.;dx=bx-ax;dz=bz-az
    for p,q in((-dx,ax+L),(dx,L-ax),(-dz,az+W),(dz,W-az)):
        if abs(p)<1e-9:
            if q<0: return False
        else:
            r=q/p
            if p<0: t0=max(t0,r)
            else: t1=min(t1,r)
            if t0>t1: return False
    return True
@njit
def juge(P,T,C,off,idx,x0,z0,nx,nz,CE):
    n=len(P); O=np.zeros((n,8))
    for m in range(n):
        x,y,z,a,L,W=P[m]; fx,fz=np.sin(a),np.cos(a); rx,rz=fz,-fx; hors=0; dmax=0.
        for sx in(-1,1):
            for sy in(-1,1):
                cx=x+fx*sx*(L/2-.3)+rx*sy*(W/2-.12); cz=z+fz*sx*(L/2-.3)+rz*sy*(W/2-.12); c,h=sol(T,C,off,idx,x0,z0,nx,nz,CE,cx,cz,y,.45)
                if c!=1: hors+=1
                if c>=0 and abs(h-y)>abs(dmax): dmax=h-y
        O[m,0]=hors; O[m,1]=dmax; hit=0
        i0=int((x-L/2-1-x0)//CE); i1=int((x+L/2+1-x0)//CE); j0=int((z-L/2-1-z0)//CE); j1=int((z+L/2+1-z0)//CE)
        for j in range(max(j0,0),min(j1,nz-1)+1):
            for i in range(max(i0,0),min(i1,nx-1)+1):
                for q in range(off[j*nx+i],off[j*nx+i+1]):
                    t=idx[q]; c=C[t]
                    if c<4 or c==8: continue
                    for hh in(.55,1.):
                        yy=y+hh; k=0; px=np.zeros(3); pz=np.zeros(3)
                        for e in range(3):
                            A=T[t,e];B=T[t,(e+1)%3]
                            if (A[1]-yy)*(B[1]-yy)<0:
                                f=(yy-A[1])/(B[1]-A[1]); px[k]=A[0]+f*(B[0]-A[0])-x; pz[k]=A[2]+f*(B[2]-A[2])-z; k+=1
                        if k==2 and seg_rect(px[0]*fx+pz[0]*fz,px[0]*rx+pz[0]*rz,px[1]*fx+pz[1]*fz,px[1]*rx+pz[1]*rz,L/2-.12,W/2-.1):
                            hit=c
        O[m,2]=hit
    return O
T=[];C=[]
for f in glob.glob('geo/*.npz'):
    k=int(os.path.basename(f)[:-4])
    if k*100<S0-700 or k*100>S1+900: continue
    q=np.load(f); T.append(q['t']);C.append(q['c'])
T=np.concatenate(T).astype('f8');C=np.concatenate(C); x0,z0=T[...,0].min(),T[...,2].min(); nx=int((T[...,0].max()-x0)//CE)+1; nz=int((T[...,2].max()-z0)//CE)+1
off,idx=grille(T,x0,z0,nx,nz,CE); P=np.array([[r[4],r[5],r[6],r[7],r[8],r[9]] for r in R],'f8'); O=juge(P,T,C,off,idx,x0,z0,nx,nz,CE)
np.save(f'juge{LV}.npy',O)
print('poses',len(R),'triangles',len(T))
import re
G=collections.OrderedDict()
for r,o in zip(R,O):
    ty=r[1]; h,dy,hit=o[:3]
    for nom,bad in(('HORS',h>=1 and ty[0]!='O' or h>=1 and ty[0]=='O'),('HAUT',abs(dy)>.25),('MUR',hit>0)):
        if not bad: continue
        cle=(nom,ty if ty[0]!='N' or 'b:' in ty else 'N', int(r[2]//50*50) if ty[0]!='Q' else int(r[3]//50*50)); g=G.setdefault(cle,[0,set(),0,None,0]); g[0]+=1; g[1].add(r[0]); v={'HORS':h,'HAUT':abs(dy),'MUR':hit}[nom]
        if v>=g[2]: g[2]=v;g[3]=[r[4],r[5],r[6],r[14],r[10],r[11]]
for k in sorted(G,key=lambda k:(k[0],k[1],k[2])): g=G[k]; print(*k,'poses',g[0],'voitures',len(g[1]),'max',round(float(g[2]),2),'xyz,s joueur,av,lat',g[3])
print('--- apparitions / disparitions en vue')
H=collections.Counter()
for e in D['E']:
    if not S0<=e[15]<=S1: continue
    av,la=e[11],e[12]
    if av>4 and av<330 and abs(la)<av*1.1+15: H[(e[0],re.sub('^N(lane|interfile|exit|enter|stop.*|emerg)$',r'N:\1',e[2]),int(e[3]//100*100) if e[2][0]!='Q' else int(e[4]//20*20),'d%d'%(int(np.hypot(av,la))//50*50))]+=1
for k,v in sorted(H.items(),key=lambda q:str(q[0])): print(*k,'x%d'%v)

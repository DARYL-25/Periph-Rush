# géométrie réelle du jeu + juge + visibilité
import numpy as np,json,re,glob,os,sys
from numba import njit
sys.path.insert(0,'/home/claude/audit')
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

@njit
def rayon(T,C,off,idx,x0,z0,nx,nz,CE,ox,oy,oz,ex,ey,ez):
    "vrai si quelque chose cache le point"
    dx,dy,dz=ex-ox,ey-oy,ez-oz; L=np.sqrt(dx*dx+dz*dz); n=int(L/.7)+2; pi=-1;pj=-1; f7=0
    for k in range(n):
        f=k/(n-1); i=int((ox+dx*f-x0)//CE); j=int((oz+dz*f-z0)//CE)
        if i<0 or j<0 or i>=nx or j>=nz or (i==pi and j==pj): continue
        pi=i;pj=j
        for q in range(off[j*nx+i],off[j*nx+i+1]):
            t=idx[q]; a,b,c=T[t,0],T[t,1],T[t,2]
            e1x,e1y,e1z=b[0]-a[0],b[1]-a[1],b[2]-a[2]; e2x,e2y,e2z=c[0]-a[0],c[1]-a[1],c[2]-a[2]
            px,py,pz=dy*e2z-dz*e2y,dz*e2x-dx*e2z,dx*e2y-dy*e2x; det=e1x*px+e1y*py+e1z*pz
            if abs(det)<1e-9: continue
            tx,ty,tz=ox-a[0],oy-a[1],oz-a[2]; u=(tx*px+ty*py+tz*pz)/det
            if u<0 or u>1: continue
            qx,qy,qz=ty*e1z-tz*e1y,tz*e1x-tx*e1z,tx*e1y-ty*e1x; v=(dx*qx+dy*qy+dz*qz)/det
            if v<0 or u+v>1: continue
            w=(e2x*qx+e2y*qy+e2z*qz)/det
            if .01<w<.985:
                if C[t]==7:
                    f7+=1
                    if f7>=10: return True
                else: return True
    return False
def charge(k0=0,k1=179,loin=True):
    T=[];C=[]
    for k in range(max(k0,0),min(k1,179)):
        q=np.load(f'/home/claude/audit/geo/{k}.npz'); T.append(q['t']);C.append(q['c'])
    if loin:
        sys.path.insert(0,'/home/claude/lybron')
        def lire(f):
            b=open(f,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; dt=np.uint16 if nv<65536 else np.uint32; return p,np.frombuffer(b,dt,ni,32+nv*16).reshape(-1,3)
        A=np.concatenate(T); lo=A.min((0,1))-250; hi=A.max((0,1))+250
        for f in glob.glob('/home/claude/lyon*/out/*m[0-9]0.bin'):
            p,i=lire(f); t=p[i]; c=t.mean(1); m=(c[:,0]>lo[0])&(c[:,0]<hi[0])&(c[:,2]>lo[2])&(c[:,2]<hi[2]); T.append(t[m].astype('f4')); C.append(np.full(m.sum(),6,'u1'))
    T=np.concatenate(T).astype('f8');C=np.concatenate(C); x0,z0=T[...,0].min(),T[...,2].min(); nx=int((T[...,0].max()-x0)//CE)+1; nz=int((T[...,2].max()-z0)//CE)+1
    off,idx=grille(T,x0,z0,nx,nz,CE); return (T,C,off,idx,x0,z0,nx,nz,CE)
J='/home/claude/periph-rush/js/'
def branches(): s=open(J+'lyon-branches-data.js').read(); return json.loads(s[s.index('['):s.rindex(']')+1])
def voies(): return json.loads(re.search(r'LY_VOIES = (\{.*?\});',open(J+'lyon-quai-data.js').read(),re.S)[1])
import pickle
sys.path.insert(0,'/home/claude/lybron')
from passe1 import sl,frame,G
_t=np.load('/home/claude/lyon5/tables.npz'); HS=_t['hS']
def pt(s,l): X,Z,tx,tz=frame(G,np.atleast_1d(np.array(s,float))); l=np.atleast_1d(l); return np.c_[X-tz*l,Z+tx*l]
def chemins():
    o={}
    for b in branches(): o['b:'+b['nom']]=np.array(b['P']).reshape(-1,3)[:,[0,2,1]]
    for k,a in voies().items(): a=np.array(a).reshape(-1,3); q=pt(a[:,0],a[:,1]); o['Q:'+k]=np.c_[q[:,0],a[:,2],q[:,1]]
    return o
def dens(P,pas): d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; t=np.arange(0,d[-1],pas); return np.c_[[np.interp(t,d,P[:,k]) for k in range(3)]].T,t
def poses(P,L=4.4,W=1.85):
    g=np.gradient(P,axis=0); a=np.arctan2(g[:,0],g[:,2]); return np.c_[P,a,np.full(len(P),L),np.full(len(P),W)]

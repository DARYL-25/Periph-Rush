# LiDAR 2023 -> grilles locales 0,5 m : sol (min/moy classe 2), surface, végétation, classe 8
import laspy,numpy as np,glob,sys
from pyproj import Transformer
from vue import pt
X0,Y0=841700.0,6516900.0
import pickle; G_=pickle.load(open('/home/claude/lyon4/axeG.pkl','rb'))[0]; k_=np.arange(10560,len(G_[0]),50); A=np.c_[G_[1][k_],k_*0,G_[2][k_]]
x0,x1=np.floor(A[:,0].min()-330),np.ceil(A[:,0].max()+330); z0,z1=np.floor(A[:,2].min()-330),np.ceil(A[:,2].max()+330)
R=.5; W=int((x1-x0)/R); H=int((z1-z0)/R); print(x0,x1,z0,z1,W,H)
tr=Transformer.from_crs(3946,2154,always_xy=True)
S=np.zeros(W*H);C=np.zeros(W*H,np.int32);MX=np.full(W*H,-99.);VG=np.zeros(W*H,np.int32);BD=np.zeros(W*H,np.int32);C8=np.zeros(W*H,np.int32);S8=np.zeros(W*H)
for f in sorted(glob.glob('/home/claude/lyon4/laz/*.laz')):
    with laspy.open(f) as F:
        h=F.header; c=[tr.transform(x,y) for x in(h.mins[0],h.maxs[0]) for y in(h.mins[1],h.maxs[1])]; xs=[q[0]-X0 for q in c]; zs=[Y0-q[1] for q in c]
        if min(xs)>x1 or max(xs)<x0 or min(zs)>z1 or max(zs)<z0: continue
        # affine locale (suffisante sur 500 m)
        g=np.array([[a,b] for a in np.linspace(h.mins[0],h.maxs[0],4) for b in np.linspace(h.mins[1],h.maxs[1],4)]); t=np.c_[tr.transform(g[:,0],g[:,1])]; m0=g.mean(0); M,_,_,_=np.linalg.lstsq(np.c_[g-m0,np.ones(16)],t,rcond=None); print(f[-15:],np.abs(np.c_[g-m0,np.ones(16)]@M-t).max(),flush=True)
        for p in F.chunk_iterator(6_000_000):
            q=np.c_[np.asarray(p.x)-m0[0],np.asarray(p.y)-m0[1],np.ones(len(p))]@M; i=((q[:,0]-X0-x0)/R).astype(int); j=((Y0-q[:,1]-z0)/R).astype(int); ok=(i>=0)&(i<W)&(j>=0)&(j<H); k=(j*W+i)[ok]; z=np.asarray(p.z)[ok]-165; c=np.asarray(p.classification)[ok]
            a=c==2; S+=np.bincount(k[a],z[a],W*H); C+=np.bincount(k[a],minlength=W*H).astype(np.int32)
            a=c==8; S8+=np.bincount(k[a],z[a],W*H); C8+=np.bincount(k[a],minlength=W*H).astype(np.int32)
            a=(c>=4)&(c<=5); VG+=np.bincount(k[a],minlength=W*H).astype(np.int32); a=c==6; BD+=np.bincount(k[a],minlength=W*H).astype(np.int32)
            a=c!=1; np.maximum.at(MX,k[a],z[a])
G=np.where(C>0,S/np.maximum(C,1),np.nan); G8=np.where(C8>0,S8/np.maximum(C8,1),np.nan)
np.savez_compressed('/home/claude/lyon4/raster.npz',x0=x0,z0=z0,R=R,sol=G.reshape(H,W).astype('f4'),haut=MX.reshape(H,W).astype('f4'),veg=np.minimum(VG,255).reshape(H,W).astype('u1'),bati=np.minimum(BD,255).reshape(H,W).astype('u1'),c8=G8.reshape(H,W).astype('f4'))

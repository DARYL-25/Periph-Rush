# tabliers des bretelles et ponts voisins (échangeur de Perrache, pont Kitchener) : cote lue dans le LiDAR là où le sol manque
import numpy as np,json,re,cv2
from tab10 import G as G0,D,SOLR,x0,z0,RA,val
from ortho import frame
from scipy.ndimage import median_filter,distance_transform_edt,gaussian_filter
FIN=35793; TXT=open('/home/claude/periph-rush/js/lyon-data.js').read(); A_=np.array(json.loads(re.search(r'LY_AXE = (.*?);',TXT)[1])).reshape(-1,2); J=json.loads(re.search(r'LY_TAB = (.*?);\n',TXT)[1])
NX=70; u=np.arange(1,NX+1.)-.0; ax=np.interp(u,np.arange(len(A_))*2.,A_[:,0]); az=np.interp(u,np.arange(len(A_))*2.,A_[:,1]); n0=FIN+1
G=(np.arange(n0+NX,dtype=float),np.r_[G0[1][:n0],ax],np.r_[G0[2][:n0],az])
V=dict(np.load(D+'tables.npz')); T={k:np.r_[V[k][:n0],np.interp(u,np.arange(len(J[k]))*5.,J[k])] for k in('hS','hN','NI','NO','SR','BR','BL')}
def monde(s,l): X,Z,tx,tz=frame(G,s); return X-tz*l,Z+tx*l
VIADUC=np.array([(35793+a,b) for a,b in((-7,10.4),(6.5,10.2),(14,8.5),(20,5),(24,0),(30,-7.5),(36,-16),(40,-24),(47,-24),(52,-17.5),(60,-16.8),(66,-16.6),(66,-9.8),(60,-8),(55,-5),(50,0),(42,10),(38,20),(20,20.5),(4,17.5),(-7,16.5))],float)
def viaduc(M):   # masque raster du viaduc courbe qui enjambe le départ
    import cv2 as c; x,z=monde(VIADUC[:,0],VIADUC[:,1]); m=np.zeros(M.shape,np.uint8); c.fillPoly(m,[np.round(np.c_[(x-x0)*2,(z-z0)*2]).astype(np.int32)],1); return m>0
def points():
    P=np.load(D+'pts_fin.npy'); x,z=monde(P[:,0].astype(float),P[:,1]); k=P[:,0]<35792; a=np.c_[x,P[:,2],z,P[:,3],P[:,0],P[:,1]][k]; P=np.load(D+'pts_deb.npy'); P=P[P[:,0]>-3]; x,z=monde(P[:,0].astype(float)+FIN,P[:,1]); return np.r_[a,np.c_[x,P[:,2],z,P[:,3],P[:,0]+FIN,P[:,1]]]
def rives(g,F,SF):
    # bords libres des tabliers : polylignes x,y,z (garde-corps et rive en béton)
    from scipy.ndimage import gaussian_filter1d as gf
    import pickle; from terre10 import ppv,bil
    O=[]; PS=np.where(np.isfinite(SOLR),SOLR,SF).astype(np.float32); cs,_=cv2.findContours(cv2.resize(g.astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        c=c[:,0].astype(float); c=np.c_[gf(c[:,0],16,mode='wrap'),gf(c[:,1],16,mode='wrap')]/4; d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; t=np.arange(0,d[-1],1.); x=np.interp(t,d,c[:,0])+x0+.1; z=np.interp(t,d,c[:,1])+z0+.1; tx=np.roll(x,-1)-np.roll(x,1); tz=np.roll(z,-1)-np.roll(z,1); h=np.hypot(tx,tz)+1e-9; nx,nz=tz/h,-tx/h
        yi=bil(np.where(g,F,np.nan_to_num(F)),x-nx*1.,z-nz*1.); i=bil(g.astype(np.float32),x+nx*2,z+nz*2).mean(); 
        if i>.5: nx,nz=-nx,-nz; yi=bil(F,x-nx,z-nz)
        yo=bil(PS,x+nx*1.6,z+nz*1.6); s,l,_=ppv(x,z); q=np.clip(s,0,len(T['NO'])-1); pres=(s<35540)&(l>T['NO'][q]-3.2)&(l<T['BR'][q]+1.7); ok=(yi-yo>.7)&~pres&(s<FIN+62)&~((s>35386)&(s<35413)&(l>-13.2)&(l<0)); ok=np.convolve(np.r_[ok[-2:],ok,ok[:2]],np.ones(5),'valid')>=3
        y=gf(yi,4,mode='wrap'); n=len(x)
        if not ok.any(): continue
        r=int(np.argmin(ok)) if not ok.all() else 0; I=[(r+k)%n for k in range(n)]; cur=[]
        for k in I+[I[-1]]*0+([I[0]] if ok.all() else []):
            if ok[k]: cur.append((x[k],y[k],z[k]))
            else:
                if len(cur)>14: O.append(cur)
                cur=[]
        if len(cur)>14: O.append(cur)
    json.dump([[round(float(v),2) for p in o[::2]+([o[-1]] if len(o)%2==0 else []) for v in p] for o in O],open(D+'rives10.json','w')); print('rives',[len(o) for o in O])
def pp_(A):
    from terre10 import pp; return pp(A)
if __name__=='__main__':
    P=points(); s,l,y,c=P[:,4],P[:,5],P[:,1],P[:,3]; k=(c==1)&(np.abs(l)<66); q=np.clip(s.astype(int),0,len(T['NO'])-1)
    nous=(s>35055)&(s<35786)&(l>np.where(s<35535,T['NO'][q]-2.6,-60))&(l<np.where(s<35535,np.where((s>35300)&(s<35346),T['BR'][q]+.2,T['BR'][q]+1.4),60)); k&=~nous; k&=~((s>35534)&(s<35787)&(l>-44)&(l<26))
    k&=(y<14)&(y>-1.5); VM=viaduc(SOLR); dv=val(VM.astype(float),P[:,0],P[:,2])>0; k=np.where(dv,(np.abs(y-np.interp(s-FIN,(-7,20,60),(3.4,3.1,4.2)))<1.1)&np.isin(c,(1,2)),k); P=P[k]; H,W=SOLR.shape; i=((P[:,2]-z0)*2).astype(int); j=((P[:,0]-x0)*2).astype(int); ok=(i>=0)&(i<H)&(j>=0)&(j<W); i,j,y=i[ok],j[ok],P[ok,1]; n=i*W+j; o=np.lexsort((y,n)); n,y=n[o],y[o]; b=np.flatnonzero(np.r_[True,n[1:]!=n[:-1]]); m=np.diff(np.r_[b,len(n)]); 
    DK=np.full(H*W,np.nan,np.float32); DK[n[b]]=y[b+(m*.35).astype(int)]; CN=np.zeros(H*W); CN[n[b]]=m; DK=DK.reshape(H,W); CN=CN.reshape(H,W)
    from terre10 import pp
    SF=np.load('/tmp/sf10.npy'); g=np.isfinite(DK)&(CN>=3)&~np.isfinite(SOLR)&(DK>SF+.9)
    g|=VM&np.isfinite(DK); g=cv2.morphologyEx(g.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); nb,lb,st,_=cv2.connectedComponentsWithStats(g); g=np.isin(lb,[a for a in range(1,nb) if st[a,4]>240])
    g|=VM
    iz,jz=np.nonzero(g&~VM); from terre10 import ppv; sz,lz,_=ppv(x0+jz/2+.25,z0+iz/2+.25); oz=(sz>FIN-12)&(sz<FIN+66)&(np.abs(lz)<30); g[iz[oz],jz[oz]]=False
    # raccord avec le sol des culées : le tablier déborde de 3 m là où les deux surfaces se rejoignent
    ii,jj=np.nonzero(g); WI=(slice(ii.min()-80,ii.max()+80),slice(jj.min()-80,jj.max()+80))
    def nn(A):   # plus proche cellule connue, dans la fenêtre utile
        w=A[WI]; o=A.copy(); o[WI]=w[tuple(distance_transform_edt(~np.isfinite(w),return_distances=False,return_indices=True))]; return o
    g0=cv2.erode(g.astype(np.uint8),np.ones((5,5),np.uint8))>0; F0=nn(np.where(g0,DK,np.nan)); SM=median_filter(SOLR,5); ext=(cv2.dilate(g.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))>0)&~g&np.isfinite(SM)&(np.abs(SM-F0)<.6)&~cv2.dilate(VM.astype(np.uint8),np.ones((15,15),np.uint8)).astype(bool); DK=np.where(ext,SM,np.where(g,DK,np.nan)); g=g|ext; import gc; gc.collect(); n1=cv2.morphologyEx(g.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))>0; i_,j_=np.nonzero(n1&~g); from terre10 import ppv; s_,l_,_=ppv(x0+j_/2+.25,z0+i_/2+.25); o_=(s_<35240)&(s_>35200)&(l_<-18)&(l_>-46); g[i_[o_],j_[o_]]=True; 
    for A_,B_ in((np.arange(35208,35224,.4),np.arange(-43.,-24.5,.4)),(np.arange(35393,35409,.4),np.arange(-13.4,-8.2,.4)),(np.arange(35330.5,35341,.4),np.arange(8.9,17.6,.4))): a_,b_=np.meshgrid(A_,B_); xx,zz=monde(a_.ravel(),b_.ravel()); g[((zz-z0)*2).astype(int),((xx-x0)*2).astype(int)]=True
    iz,jz=np.nonzero(g&~VM); sz,lz,_=ppv(x0+jz/2+.25,z0+iz/2+.25); oz=(sz>FIN-12)&(sz<FIN+66)&(np.abs(lz)<30); g[iz[oz],jz[oz]]=False; ge=cv2.erode(g.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0; F=np.where(ge&np.isfinite(DK),DK,np.nan); Fp=nn(F); Fp=median_filter(Fp,9); w=g.astype(np.float32); Fp=cv2.GaussianBlur(Fp*w,(0,0),2)/np.maximum(cv2.GaussianBlur(w,(0,0),2),1e-3); wv=cv2.GaussianBlur(VM.astype(np.float32),(0,0),9); Fv=cv2.GaussianBlur(np.where(VM,Fp,0).astype(np.float32),(0,0),9)/np.maximum(wv,1e-3); Fp=np.where(VM,Fv,Fp); i_,j_=np.nonzero(g); from terre10 import ppv; s_,l_,_=ppv(x0+j_/2+.25,z0+i_/2+.25); o_=(s_>35325)&(s_<35334)&(l_>0); Fp[i_[o_],j_[o_]]=np.minimum(Fp[i_[o_],j_[o_]],T['hS'][s_[o_]]-.03); np.savez(D+'dk10.npz',g=g,F=Fp)
    print(g.sum()/4,'m²')
    del DK,CN,P; gc.collect(); rives(g,Fp,SF)
    from plan10 import strip
    from ortho import sample
    O=[]
    for a in((35040,35460),(35440,35860)):
        import plan10; plan10.G=G; plan10.L=len(G[0]); x,z=strip(*a); im=sample(x,z,1); gg=val(np.where(g,1.,0),x.ravel(),z.ravel()).reshape(x.shape)>0; h=val(Fp,x.ravel(),z.ravel()).reshape(x.shape); c=cv2.applyColorMap(np.clip((h+2)/14*255,0,255).astype(np.uint8),cv2.COLORMAP_TURBO); im[gg]=(im[gg]*.4+c[gg]*.6).astype(np.uint8)
        for r in range(int(a[0]),int(a[1]),20):
            for e in range(-55,60,8):
                v=h[int((e+65)*4),int((r-a[0])*4)]
                if gg[int((e+65)*4),int((r-a[0])*4)]: cv2.putText(im,f'{v:.1f}',(int((r-a[0])*4),int((e+65)*4)),0,.35,(255,255,255),1)
        O.append(im)
    cv2.imwrite('/tmp/m.jpg',np.vstack(O))

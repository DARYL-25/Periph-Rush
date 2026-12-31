# tranchées à ciel ouvert entre les tunnels (Saône, porte de Vaise) : sol, talus et murs d'après LiDAR et orthophoto 5 cm
#  s<c> : relief + murs (une seule texture : orthophoto nettoyée en haut, parements en bas) ; rt/<c> : chaussée
import sys,json,cv2,numpy as np,os
from ortho import bande,frame
from tab8 import val,pt,G,RA,SOLR,HAR,D
from scipy.ndimage import distance_transform_edt, median_filter, gaussian_filter
T=dict(np.load(D+'tables.npz')); VEG=RA['veg']; HM=2048; LG=62.; NSOL=1480; HP=(HM-NSOL)//2
BLOCS=[(28200,28221,0),(28221,28312,1),(28312,28421,1),(28421,28500,0),(29500,29567,0),(29567,29638,1),(29638,30000,1),(30000,30100,0)]
CH=[282,283,284,295,296,297,298,299,300]
# trous du sol LiDAR (bâtiments, véhicules, ponts) : plus proche voisin puis lissage
k_=~np.isfinite(SOLR); _,ij=distance_transform_edt(k_,return_indices=True); SF=SOLR[ij[0],ij[1]]; SF=median_filter(SF,3)
def sol(s,l):
    x,z=pt(np.asarray(s,float).ravel(),np.asarray(l,float).ravel()); fx,fz=(x-float(RA['x0']))*2-.5,(z-float(RA['z0']))*2-.5; i,j=np.floor(fx).astype(int),np.floor(fz).astype(int); a,b=fx-i,fz-j; i=np.clip(i,0,SF.shape[1]-2);j=np.clip(j,0,SF.shape[0]-2)
    v=(SF[j,i]*(1-a)+SF[j,i+1]*a)*(1-b)+(SF[j+1,i]*(1-a)+SF[j+1,i+1]*a)*b; return v.reshape(np.shape(s))
# véhicules, ponts et ombres à effacer : (s0,s1,l0,l1, décalage de la source)
AUTO=[(28366,28373.5,-10.8,-7.5,13),(28223,28231,2.,4.9,26),(28221,28225,6.5,9,12),(28265.5,28273,2.5,5.2,26),(28272,28281,6.5,8.75,-13),(28271,28279,9.2,16.2,9),(28348.5,28356,3.7,6.8,26),(28368,28376,5.4,8.1,13),(28402,28410,5.4,8.1,-13),(28384,28395,15.5,31,-12),(28386,28421,-2.2,2.1,-36),(28355,28357,-1,3.8,4),
 (29589,29597.5,5.6,8.4,-13),(29567,29609.5,.2,4.5,41.4),(29618,29626,5.1,8.1,13),(29627.5,29634.5,11.1,14.1,-9),(29656,29663.5,12.5,15.4,10),(29686.5,29696.5,10.8,19.5,-12),(29714.5,29723.5,13.6,17.2,11),(29604,29611.5,-7,-4,13),(29677,29684.5,-4.2,-1.2,13),(29689,29697,-7.3,-4.4,13),(29744,29752.5,-6.1,-.1,-13),(29731,29740,-12.9,-9.8,-11),(29744,29752,-14.3,-10.7,-9),
 (29750,29767.5,-9.2,10,-17.5),(29766,29775,5,8,12.9),(29781.5,29790,-6.1,-2.1,13),(29798,29806,-4.6,-.9,-13),(29805.5,29825.5,-9.2,10,20.5),(29823.5,29832,-14.2,-10.7,10),(29852,29860.5,-13.9,-10.8,11),(29869,29878,-13.9,-10.8,11),(29823,29832,12.8,18.4,-11),(29837,29845.5,11.3,14.6,20),(29847,29855,11.6,14.7,12),(29835,29844,17.5,22.4,11),(29868,29876,14.7,18,12.8),(29893,29902,16,19.7,-13),(29904.5,29913.5,16.4,20,-13),(29910,29918.5,12,15.2,-13),
 (29878.5,29886.5,1.8,5,13),(29860,29867.5,4.9,8,13),(29894,29902.5,5,8,-13),(29912,29935,-8.9,10,-23.4),(29991,30000,-6.6,-3.3,-13),(29959.5,29968.5,4.8,8,-13),(29965,30000,-.6,5.6,-38.7),(29914,29938,-28,-9,-25),(29914,29938,10.2,29,-25.7),(29687,29690,-1,4,4),(29822.5,29918,-8.9,-6.6,0)]
def retouche(im,s0,l0,ps,pl):
    "im : lignes = latéral, colonnes = abscisse ; copie depuis un endroit propre, bords fondus"
    H,W=im.shape[:2]; o=im.astype(np.float32)
    for a,b,c,d,dec in AUTO:
        if dec==0 or b<s0-50 or a>s0+W*ps+50: continue
        i0,i1=int((a-s0)/ps),int((b-s0)/ps); j0,j1=int((c-l0)/pl),int((d-l0)/pl); sh=int(round(dec/ps))
        I=np.arange(max(0,i0),min(W,i1)); I=I[(I+sh>=0)&(I+sh<W)]; J0,J1=max(0,j0),min(H,j1)
        if len(I)<2 or J1-J0<2: continue
        src=o[J0:J1][:,I+sh]; m=np.zeros((J1-J0,len(I)),np.float32); e=max(2,int(.35/ps)); m[2:-2,e//2:-e//2 or None]=1; m=cv2.GaussianBlur(m,(0,0),e/2)
        if I[0]==0: m[:,:e*2]=m[:,e*2:e*2+1]
        if I[-1]==W-1: m[:,-e*2:]=m[:,-e*2-1:-e*2]
        o[J0:J1][:,I]=o[J0:J1][:,I]*(1-m[...,None])+src*m[...,None]
    return np.clip(o,0,255).astype(np.uint8)
def ton(im): f=im.astype(np.float32)/255; f=f**.88; f[...,0]*=.965; return np.clip(f*255,0,255).astype(np.uint8)
def ortho_l(c,l0,l1,ps,pl):
    "bande élargie de 45 m de part et d'autre pour les retouches"
    M=45; s=np.arange(c*100-M,c*100+100+M,ps)[:int(round((100+2*M)/ps))]; l=np.arange(l0,l1,pl); X,Z,tx,tz=frame(G,s); from ortho import sample
    x=X[None]-tz[None]*l[:,None]; z=Z[None]+tx[None]*l[:,None]; im=sample(x,z,1); return im,x,z,int(round(M/ps))
def texture_sol(c):
    ps=100/2048; pl=2*LG/NSOL; im,x,z,m=ortho_l(c,-LG,LG-1e-6,ps,pl); im=retouche(im,c*100-45,-LG,ps,pl)
    vg=(val(VEG,x,z)>0)&(val(HAR,x,z)-val(SF,x,z)>1.8); f=im.astype(int); ve=(f[...,1]>f[...,2]+3)&(f[...,1]>f[...,0]+6); k=cv2.dilate((vg|(ve&vg)).astype(np.uint8),np.ones((9,9),np.uint8)); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),4)[...,None]
    rg=np.random.default_rng(c); H,W=im.shape[:2]; q=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*26; q2=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),9)*130; he=np.stack([58+q*.7+q2*.4,86+q+q2*.6,86+q+q2],2)
    if c in(283,284):   # talus de béton projeté entre le périphérique et la bretelle
        ii=np.clip((c*100-45+np.arange(W)*ps).astype(int),0,31000); LA=(-LG+np.arange(H)*pl)[:,None]; sv=ii[None].astype(float); re=np.interp(sv,(28340,28360,28380,28400,28421,28430),(12.7,14.7,16,17,16.6,16.)); w=np.clip((LA-T['BR'][ii][None]-.3)/.4,0,1)*np.clip((re-LA)/.5,0,1)*np.clip((sv-28338)/8,0,1)*np.clip((28424-sv)/2,0,1); w=cv2.GaussianBlur(w.astype(np.float32),(0,0),3)[...,None]*.85; im=im*(1-w)+(np.array((84,100,120.))[None,None]+np.stack([q+q2*1.2]*3,2)*.9)*w
    im=im*(1-k)+he*k; return ton(np.clip(im,0,255).astype(np.uint8))[:, m:m+2048]
# ---------- parements ----------
def beton(H,W,rg,base,e): return np.array(base,np.float32)[None,None]+(cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*9+cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),22)*170+cv2.resize(rg.normal(0,7,(1,W//5)).astype(np.float32),(W,H)))[...,None]*e
def raye(c):   # béton clair, bandes de brique
    rg=np.random.default_rng(c+5); im=beton(HP,2048,rg,(140,150,156),1.); py=HP/HT(c)
    for y in np.arange(.9,HT(c),1.35): j=int(HP-y*py); im[max(0,j-max(2,int(.28*py))):j]=im[max(0,j-max(2,int(.28*py))):j]*.35+np.array((62,70,118))*.65
    for u in np.arange(0,100,6.): i=int(u*20.48); im[:,i:i+2]*=.72
    return im
def nervure(c):   # panneaux sombres nervurés (porte de Vaise)
    rg=np.random.default_rng(c+9); im=beton(HP,2048,rg,(40,44,50),.42); r=np.arange(2048)%4; im*=np.array((.66,1.1,1.28,.96))[r][None,:,None]; py=HP/HT(c)
    for k,y in enumerate(np.arange(1.05,HT(c),1.35)):
        j=int(HP-y*py); im[max(0,j-3):j+1]*=.55
    j=int(HP-3.9*py); im[j-int(.5*py):j]=im[j-int(.5*py):j]*.7+np.array((44,52,84))*.3   # bande brune
    for u in np.arange(0,100,2.5): i=int(u*20.48); im[:,i:i+2]*=.6
    j=int(HP-.95*py); im[j:]=beton(HP-j,2048,rg,(128,136,140),.8); return im
def HT(c): return 26. if c<290 else 10.
def rocher(c):
    f=D+f'rocher_{c}.png'; return cv2.imread(f).astype(np.float32) if os.path.exists(f) else beton(HP,2048,np.random.default_rng(c),(70,84,100),1.6)
# ---------- maillage ----------
def bloc(s0,s1,ouvert):
    S=np.unique(np.r_[s0,np.arange(np.ceil(s0),s1,1.),s1]); i=np.clip(S.astype(int),0,len(T['hS'])-1); fr=[np.r_[np.arange(0,18,.5),np.arange(18,34,1.),np.arange(34,52,2.)],]; out=[]
    q=np.clip(S,s0+.6,s1-.6)
    if ouvert:
        for sg in(1,-1):
            e=(T['BR'][i]+.42) if sg>0 else (T['NO'][i]-1.72); h=T['hS' if sg>0 else 'hN'][i]; d=fr[0]; l=e[:,None]+sg*d[None]; l=np.clip(l,-LG+.1,LG-.1); y=sol(np.repeat(q[:,None],len(d),1),l+sg*.3); y[:,0]=np.where(np.abs(y[:,0]-h)<.45,h,y[:,1]); 
            if sg>0 and s0>29600: k_=(l>9.5)&(l<15.4)&(q[:,None]<29657); hh_=h[:,None]; y=np.where(k_,hh_+(y-hh_)*np.clip((q[:,None]-29638)/19,0,1),y)
            if sg>0 and s0>29600: ram=(l>9.6)&(l<14.8)&(q[:,None]>29973); y=np.where(ram,np.interp(q,(29973,30000),(10.83,8.55))[:,None],y)   # bretelle d'entrée, sous la tête du tunnel
            l=np.c_[l[:,0]-sg*.06,l]; y=np.c_[h-.02,y]; out.append((np.repeat(S[:,None],l.shape[1],1),l,y,sg))
    else:
        l=np.arange(-LG+.1,LG,1.); l=np.repeat(l[None],len(S),0); y2=sol(np.repeat(np.clip(S,s0+(3 if s0>28300 else 0),s1-(3 if s1 in(28221,29567) else 0))[:,None],l.shape[1],1),l); y=sol(np.repeat(np.clip(S,s0+.6,s1-.6)[:,None],l.shape[1],1),l); tb=(l>T['NO'][i][:,None]-1.6)&(l<np.where((S>=30000)&(S<30075),17.5,T['BR'][i]+1.2)[:,None]); y=np.where(tb,np.maximum(y2,np.maximum(T['hS'][i],T['hN'][i])[:,None]+np.where((S>28420)&(S<28456),5.95,6.6)[:,None]),y); out.append((np.repeat(S[:,None],l.shape[1],1),l,y,0))
    return out
def chunk(c):
    P=[];I=[];U=[];n=0; h0=c*100
    for a,b,ouv in BLOCS:
        a,b=max(a,h0),min(b,h0+100)
        if b-a<1: continue
        for s,l,y,sg in bloc(a,b,ouv):
            ns,nl=s.shape; x,z=pt(s.ravel(),l.ravel()); V=np.c_[x,y.ravel(),z]; ix=np.arange(ns*nl).reshape(ns,nl); A,B,C,E=ix[:-1,:-1].ravel(),ix[1:,:-1].ravel(),ix[1:,1:].ravel(),ix[:-1,1:].ravel(); F=np.r_[np.c_[A,C,B],np.c_[A,E,C]]
            N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); w=np.linalg.norm(N,axis=1); k=w>1e-6; F=F[k]; N=N[k]/w[k,None]; F[N[:,1]<0]=F[N[:,1]<0][:,::-1]
            lm=l.ravel()[F].mean(1); mur=np.abs(N[:,1])<.62
            if ouv and sg>0 and c<290:   # banquettes de la paroi rocheuse : même parement
                sm=s.ravel()[F].mean(1); ram=np.interp(sm,(28312,28313,28340,28360,28380,28400,28421),(0,15.6,17.6,19.6,21.5,25.5,26)); st=np.abs(np.diff(y,axis=1))>.55*np.maximum(np.abs(np.diff(l,axis=1)),1e-3); st&=l[:,1:]<44; lt=np.array([l[a,1:][st[a]].max() if st[a].any() else 0 for a in range(ns)]); mur|=(lm>ram)&(lm<np.interp(sm,s[:,0],lt)+.3); mur&=lm>ram
            ii=np.clip(s.ravel().astype(int),0,len(T['hS'])-1); hh=y.ravel()-np.where(l.ravel()>0,T['hS'][ii],T['hN'][ii]); u=(s.ravel()-h0)/100
            for g in(0,1,-1):   # 0 : sol ; 1 : parement de droite ; -1 : de gauche
                m=~mur if g==0 else mur&((lm>0)==(g>0))
                if not m.any(): continue
                f=F[m]; q=np.unique(f); r=np.full(len(V),-1); r[q]=np.arange(len(q))
                v=(l.ravel()[q]+LG)/(2*LG)*NSOL/HM if g==0 else ((NSOL+HP if g>0 else NSOL+2*HP)-1.5-np.clip(hh[q]/HT(c),0,1)*(HP-3))/HM
                P.append(V[q]); U.append(np.c_[np.clip(u[q],0,1),v]); I.append(r[f]+n); n+=len(q)
    return np.concatenate(P),np.concatenate(I),np.concatenate(U)
def route(c):
    "chaussée : orthophoto nettoyée ; les tunnels sont couverts par une texture commune"
    k=np.arange(c*100,c*100+101); a=np.floor((T['NO'][k]-1.9).min()); b=np.ceil((T['BR'][k]+.6).max()); n=int(round((b-a)/.06)); ps=100/2048
    im,x,z,m=ortho_l(c,a,a+n*.06-1e-6,ps,.06); im=retouche(im,c*100-45,a,ps,.06)[:,m:m+2048]
    return im,a,n
if __name__=='__main__':
    from passe2 import ecrire,normales; O=D+'out/'
    for c in [int(q) for q in sys.argv[1:]] or CH:
        P,I,U=chunk(c); N=normales(P,I); ecrire(O+f's{c}.bin',P,N,U,I)
        im=np.zeros((HM,2048,3),np.float32); im[:NSOL]=texture_sol(c); im[NSOL:NSOL+HP]=rocher(c) if c<290 else nervure(c); im[NSOL+HP:]=(rocher(c)[:, ::-1]*.86 if c<290 else nervure(c))[:HM-NSOL-HP]; cv2.imwrite(O+f's{c}.png',np.clip(im,0,255).astype(np.uint8))
        r,a,n=route(c); cv2.imwrite(D+f'rt/{c}.png',ton(r)); json.dump([float(a),n],open(D+f'rt/{c}.json','w')); print(c,len(I),a,n,flush=True)

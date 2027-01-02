# v93 : feux arrière du grand break sportif (ouragan) élargis vers l'intérieur, et fine bande de clignotant dynamique au milieu.
# python3 rs6.py <dépôt>   (une seule fois, sur des GLB v92)
import sys,json,numpy as np; sys.path.insert(0,sys.argv[1]+'/tools/cars'); R=sys.argv[1]
src=open(R+'/tools/cars/optiques91.py').read(); i=src.index('def traite(f,c)'); exec(src[:i])
HAUT=[(.395,.884),(.66,.906),(.86,.912)]; BAS=[(.43,.812),(.60,.800),(.86,.800)]   # (z, y) des bords du feu
def dedans(P):   # >0 dans le contour
    z=np.abs(P[:,2]); y=P[:,1]; h=np.interp(z,*zip(*HAUT)); b=np.interp(z,*zip(*BAS)); g=.395+(.884-y)*(.43-.395)/(.884-.812)
    return h,b,g,z,y
lent=None
for suf in('','_hi','_far','_ufar'):
    f=f'{R}/assets/cars56/ouragan{suf}.glb'; J,A=lire(f); noms=[m['name'] for m in J['materials']]; iR=noms.index('lensR'); neufs=[]
    for no in J['nodes']:
        if 'mesh' not in no or no.get('name','').startswith('Wheel'): continue
        for p in J['meshes'][no['mesh']]['primitives']:
            nom=noms[p['material']]; at=p['attributes']; P=A[at['POSITION']].astype(float); N=A[at['NORMAL']].astype(float); F=A[p['indices']].reshape(-1,3).astype(int)
            if nom!='paint' and nom!='body' and not nom.lower().startswith('paint') : continue
            C=P[F].mean(1); zone=(C[:,0]<-2.25)&(C[:,1]>.74)&(C[:,1]<.97)&(np.abs(C[:,2])>.30)&(np.abs(C[:,2])<.72)&(N[F].mean(1)[:,0]<-.3)
            reste=[F[~zone]]; V=np.c_[P,N]; Z=F[zone]
            for k in range(3):   # coupes successives : bord intérieur, bas, haut
                h,b,g,z,y=dedans(V); q=[z-g,y-b,h-y][k]; V,Z,neg=decoupe(V,Z,q); reste.append(neg)
            print(suf or 'moyen',nom,'triangles pris',len(Z)); neufs.append((V[:,:3],V[:,3:6],Z))
            F=np.concatenate(reste); ex={k:A[v] for k,v in at.items() if k not in('POSITION','NORMAL')}; n0=len(P); assert all(len(x)==n0 for x in ex.values())
            # attributs supplémentaires des sommets nouveaux : ceux du sommet d'origine le plus proche
            if len(V)>n0:
                pr=[int(np.argmin(((P-v)**2).sum(1))) for v in V[n0:,:3]]
                for k,x in ex.items(): A[at[k]]=np.concatenate([x,x[pr]])
            A[at['POSITION']]=V[:,:3].astype('f4'); M=V[:,3:6]/np.linalg.norm(V[:,3:6],axis=1)[:,None]; t=A[at['NORMAL']].dtype
            A[at['NORMAL']]=(M if t==np.float32 else np.round(M*np.iinfo(t).max)).astype(t); ti=np.uint32 if len(V)>65535 else A[p['indices']].dtype; A[p['indices']]=F.reshape(-1,1).astype(ti)
    # on ajoute les morceaux à la première lentille arrière
    for me in J['meshes']:
        for p in me['primitives']:
            if p['material']!=iR or neufs is None or not (A[p['attributes']['POSITION']][:,0]<-2.2).any(): continue
            at=p['attributes']; assert set(at)<={'POSITION','NORMAL'}; P=A[at['POSITION']]; N=A[at['NORMAL']]; I=A[p['indices']]; Lp=[P.astype('f4')];Ln=[N];Li=[I.reshape(-1).astype(int)]; n=len(P)
            P0=P.astype(float);N0=N.astype(float);N0/=np.linalg.norm(N0,axis=1)[:,None];F0=I.reshape(-1,3).astype(int);C0=P0[F0].mean(1);k=(C0[:,0]<-2)&(C0[:,1]<1.0)&(np.abs(C0[:,2])>.4)&(N0[F0].mean(1)[:,0]<-.2); neufs.append((P0+N0*.011,N0,F0[k]))   # vitre lisse par-dessus l'ancien feu en relief
            for V,M,Z in neufs:
                u,i=np.unique(Z,return_inverse=True); m=M[u]/np.linalg.norm(M[u],axis=1)[:,None]; Lp.append((V[u]+m*.0015).astype('f4')); Ln.append((m if N.dtype==np.float32 else np.round(m*np.iinfo(N.dtype).max)).astype(N.dtype)); Li.append(i.reshape(-1)+n); n+=len(u)
            A[at['POSITION']]=np.concatenate(Lp);A[at['NORMAL']]=np.concatenate(Ln);A[p['indices']]=np.concatenate(Li).reshape(-1,1).astype(I.dtype); neufs=None
    if suf=='':
        V=[];Fz=[];n=0
        for no in J['nodes']:
            if 'mesh' not in no or no.get('name','').startswith('Wheel'): continue
            for p in J['meshes'][no['mesh']]['primitives']:
                if p['material']!=iR: continue
                P=A[p['attributes']['POSITION']].astype(float);N=A[p['attributes']['NORMAL']].astype(float);N/=np.linalg.norm(N,axis=1)[:,None];F=A[p['indices']].reshape(-1,3).astype(int);C=P[F].mean(1);F=F[(C[:,0]<-2)&(C[:,2]>.3)&(C[:,1]<1.0)&(N[F].mean(1)[:,0]<-.25)]; V.append(np.c_[P,N]);Fz.append(F+n);n+=len(P)
        lent=(np.concatenate(V),np.concatenate(Fz))
    ecrire(f,J,A)
# surfaces allumées : trois bandes posées sur l'enveloppe arrière des quatre finesses du modèle
tr=[]
for suf in('','_hi','_far','_ufar'):
    J,A=lire(f'{R}/assets/cars56/ouragan{suf}.glb')
    for no in J['nodes']:
        if 'mesh' not in no or no.get('name','').startswith('Wheel'): continue
        for p in J['meshes'][no['mesh']]['primitives']:
            P=A[p['attributes']['POSITION']].astype(float)[A[p['indices']].reshape(-1,3).astype(int)]; C=P.mean(1); tr.append(P[(C[:,0]<-2)&(P[:,:,2].max(1)>.35)&(P[:,:,1].max(1)>.76)&(P[:,:,1].min(1)<.95)])
T=np.concatenate(tr)
def env(z,y):   # abscisse la plus en arrière au point (z, y)
    a,b,c=T[:,0],T[:,1],T[:,2]; d=(b[:,2]-a[:,2])*(c[:,1]-a[:,1])-(c[:,2]-a[:,2])*(b[:,1]-a[:,1]); k=np.abs(d)>1e-12
    with np.errstate(all='ignore'): u=((z-a[:,2])*(c[:,1]-a[:,1])-(c[:,2]-a[:,2])*(y-a[:,1]))/d; v=((b[:,2]-a[:,2])*(y-a[:,1])-(z-a[:,2])*(b[:,1]-a[:,1]))/d
    k&=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); return (a[:,0]+u*(b[:,0]-a[:,0])+v*(c[:,0]-a[:,0]))[k].min()
mil=lambda z:np.interp(z,[.42,.84],[.849,.860]); bord=lambda y:.395+(.884-y)*(.035/.072)+.008
def bande(bas,haut,n,d):
    p=[];f=[];m=4
    for i in range(n+1):
        for j in range(m+1):
            t=i/n; z=.60; 
            for _ in range(4): y=bas(z)+(haut(z)-bas(z))*j/m; z0=bord(y); z=z0+(.792-z0)*t
            y=bas(z)+(haut(z)-bas(z))*j/m; p+=[env(z,y)-d,y,z]
    for i in range(n):
        for j in range(m): a=i*(m+1)+j; b=a+m+1; f+=[a,b,a+1,b,b+1,a+1]
    return p,f
H=lambda z:np.interp(z,*zip(*HAUT)); B_=lambda z:np.interp(z,*zip(*BAS))
p1,f1=bande(lambda z:mil(z)+.015,lambda z:H(z)-.005,24,.004); p2,f2=bande(lambda z:B_(z)+.005,lambda z:mil(z)-.015,24,.004); pb,fb=bande(lambda z:mil(z)-.0085,lambda z:mil(z)+.0085,24,.007)
mm=lambda p:[int(round(v*1000)) for v in p]
q=R+'/assets/cars58/feux.json'; f=json.load(open(q)); f['ouragan']['stop']=dict(p=mm(p1+p2),f=f1+[i+len(p1)//3 for i in f2]); f['ouragan']['cr']=dict(p=mm(pb),f=fb); json.dump(f,open(q,'w'),separators=(',',':'))
P=np.array(pb).reshape(-1,3); print(P.min(0),P.max(0))

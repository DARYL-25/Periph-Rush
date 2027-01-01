import numpy as np,json
Z=np.load('limites.npz'); L=json.load(open('lim.json')); N=35793
e1=np.array([l[1] for l in L]); e0=np.array([l[0] for l in L]); mx=np.array([l[4] for l in L]); mn=np.array([l[3] for l in L])
def env(v,t,f,n=2):     # enveloppe sur ± n m : la limite la plus serrée, et son type
    o=v.copy(); k=t.copy()
    for d in range(-n,n+1):
        a=np.roll(v,d); b=np.roll(t,d); m=(a<o) if f else (a>o); o[m]=a[m]; k[m]=b[m]
    return o,k
D,dt=Z['R'][:,0].copy(),Z['R'][:,1].copy(); G,gt=Z['G'][:,0].copy(),Z['G'][:,1].copy()
def ferme(v,t,n,sg,masque=None):      # efface les creux plus courts que n m (sg=1 : limite droite) : bosse du terrain, feuillage, piquet
    w=v*sg; a=np.max([np.roll(w,d) for d in range(0,n)],0); b=np.min([np.roll(a,-d) for d in range(0,n)],0); m=b>w+.25
    if masque is not None: m&=masque
    o=v.copy(); k=t.copy(); o[m]=b[m]*sg; i=np.nonzero(m)[0]; k[i]=0; return o,k
D,dt=ferme(D,dt,5,1); G,gt=ferme(G,gt,5,-1); D,dt=ferme(D,dt,26,1,dt==0); G,gt=ferme(G,gt,26,-1,gt==0)
# bretelle encore ouverte (pas de nez) : la limite est celle de la bretelle
for k in Z.files:
    if k[0]=='X':
        for r in Z[k]:
            q=int(r[0]); e=[x for x in L[q][7] if x[0]==int(k[1:])]
            if e and e[0][3]==0 and dt[q]==0 and r[3]>D[q]+.3: D[q]=r[3]; dt[q]=r[4]
D,dt=ferme(D,dt,26,1,dt==0)
for k in Z.files:                      # nez des sorties : un vrai choc
    if k[0]=='X':
        q=[int(r[0]) for r in Z[k] if any(x[0]==int(k[1:]) and x[3] for x in L[int(r[0])][7])]
        if q: dt[q[0]-2:q[0]+12]=1
fl=np.minimum(mx+.1,e1+.45); m=D<fl; print('plancher D',m.sum()); D[m]=fl[m]; fl=np.maximum(mn-.1,e0-.35); m=G>fl; print('plancher G',m.sum()); G[m]=fl[m]
D,dt=env(D,dt,1); G,gt=env(G,gt,0)
D=np.maximum(D,np.minimum(mx+.1,e1+.45)); G=np.minimum(G,np.maximum(mn-.1,e0-.35))
AL=''.join(chr(c) for c in range(35,127) if chr(c) not in "\\'`")   # 89 signes
def enc(v,t,f):
    w=[]
    for i in range(0,len(v),2):
        a,b=v[i:i+2],t[i:i+2]; j=a.argmin() if f else a.argmax(); q=int(round((a[j]+16)*10)); q=max(0,min(q,800)); q=q*2+int(b[j]); w.append(AL[q//89]+AL[q%89])
    return ''.join(w)
X={}
for k in Z.files:
    if k[0]!='X': continue
    v=Z[k].copy(); i=int(k[1:])
    if len(v)>12: v[:,1],v[:,2]=ferme(v[:,1],v[:,2],4,-1); v[:,3],v[:,4]=ferme(v[:,3],v[:,4],4,1)
    g,gk=np.minimum(v[:,1],v[:,5]+.3),v[:,2]; d,dk=np.maximum(v[:,3],v[:,6]-.3),v[:,4]
    ng=g.copy();nk=gk.copy();nd=d.copy();mk=dk.copy()
    for s in(-2,-1,1,2):
        a=np.roll(g,s);b=np.roll(gk,s);c=np.roll(d,s);e=np.roll(dk,s)
        if s>0:a[:s],c[:s]=g[:s],d[:s]
        else:a[s:],c[s:]=g[s:],d[s:]
        m=a>ng;ng[m]=a[m];nk[m]=b[m];m=c<nd;nd[m]=c[m];mk[m]=e[m]
    ng=np.minimum(ng,v[:,5]+.3); nd=np.maximum(nd,v[:,6]-.3); X[i]=[int(v[0,0]),enc(ng,nk,0),enc(nd,mk,1)]
js="// généré par tools/lyon/v87/limites_ecrit.py : vraies limites de conduite relevées dans la géométrie du jeu, tous les 2 m\n// deux signes par valeur : ((latéral + 16) × 10) × 2 + (1 = obstacle dur, 0 = bord sans barrière)\nexport const LY_LIM_D = "+json.dumps(enc(D,dt,1))+";\nexport const LY_LIM_G = "+json.dumps(enc(G,gt,0))+";\nexport const LY_LIM_X = "+json.dumps(X,separators=(',',':'))+";\n"
open('/home/claude/periph-rush/js/lyon-limites-data.js','w').write(js); print(len(js)); np.savez('limfin.npz',D=D,G=G,dt=dt,gt=gt)

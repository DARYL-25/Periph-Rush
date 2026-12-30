from reste import *
from bouts import vues
RS=[];vu=set()
for d_ in('lyon2','lyon5','lyon'):
    try: F=json.load(open(f'/home/claude/{d_}/routes.json'))
    except Exception as e: continue
    for f in(F['features'] if isinstance(F,dict) else F):
        p=f['properties']
        if p['cleabs'] in vu or p['nature'] in('Sentier','Chemin','Piste cyclable','Escalier','Route empierrée') or f['geometry']['type']!='LineString': continue
        vu.add(p['cleabs']); c=np.array(f['geometry']['coordinates'],float); c=np.c_[c[:,0]-841700,c[:,2]-165,6516900-c[:,1]]; RS.append((c,p.get('sens_de_circulation') or '',p['cleabs']))
def suites(p,d,arr,Lmax=420):
    "chemins possibles depuis p dans la direction d (sens de marche si arr=False, à contre-courant sinon)"
    A=[]
    for c,s,i in RS:
        if s!='Sens inverse': A.append(c)
        if s!='Sens direct': A.append(c[::-1])
    if arr: A=[c[::-1] for c in A]
    K=lambda q:(round(q[0]),round(q[2])); D={}
    for i,c in enumerate(A): D.setdefault(K(c[0]),[]).append(i)
    best=(1e9,None,None)
    for i,c in enumerate(A):
        if np.hypot(c[:,0]-p[0],c[:,2]-p[2]).min()>80 and np.hypot(*(c[0]-c[-1])[[0,2]])<120: continue
        q,t=dens(c,1.)
        if len(q)<3: continue
        g=np.gradient(q[:,[0,2]],axis=0); g/=np.hypot(*g.T)[:,None]+1e-9; m=np.hypot(q[:,0]-p[0],q[:,2]-p[2])+10*(1-g@d); j=m.argmin()
        if m[j]<best[0]: best=(m[j],i,q[j:])
    out=[]; pile=[(best[2],best[1],0)]
    while pile:
        q,i,n=pile.pop(); L=len(q); c=A[i]; k=D.get(K(c[-1]),[]); t=(c[-1]-c[-2])[[0,2]]; t=t/np.hypot(*t); nx=[]
        for j in k:
            v=(A[j][1]-A[j][0])[[0,2]]; v=v/np.hypot(*v)
            if v@t>-.3: nx.append((v@t,j))
        if L>Lmax or not nx or n>12: out.append(q[:Lmax]); continue
        for a,j in sorted(nx)[::-1][:3]: pile.append((np.r_[q,dens(A[j],1.)[0]],j,n+1))
    print('accroche',round(best[0],1),'variantes',len(out)); return out
if __name__=='__main__':
    M=charge(); C=pickle.load(open('chemins2.pkl','rb')); P0=chemins()
    for n,arr in(('Q:A',True),('Q:B',True),('Q:PA',True),('Q:PA',False),('Q:PB',True),('Q:PB',False),('b:E8',True),('b:X8',False)):
        P=C[n]; p=P[0] if arr else P[-1]; d=(P[0]-P[6])[[0,2]] if arr else (P[-1]-P[-7])[[0,2]]; d/=np.hypot(*d); V=suites(p,d,arr); R=[]
        for q in V:
            for u in range(5,len(q),8):
                if np.hypot(G[1]-q[u,0],G[2]-q[u,2]).min()>12:
                    e=q[u].copy(); k=np.flatnonzero(np.hypot(G[1]-e[0],G[2]-e[2])<300); v=[]
                    for a in np.unique((G[0][k]//400).astype(int)): v+=vues(e,M,a*400+200)
                    if min([z for _,z in v],default=999)>200: R.append((u,q[:u+1])); break
        if R: R.sort(key=lambda r:r[0]); s,l=sl(R[0][1][-1:,0],R[0][1][-1:,2]); print(n,'arr' if arr else 'part','caché après',[r[0] for r in R],'fin s',int(s[0]),'l',int(l[0])); pickle.dump(R[0][1],open(f'pro_{n[2:]}_{int(arr)}.pkl','wb'))
        else: print(n,arr,'rien')

from reste import *
import monde
from bouts import vues as _v
RS=[];vu=set()
for d_ in('lyon8','lyon7','lyon2','lyon5'):
    F=json.load(open(f'/home/claude/{d_}/routes.json')); F=F['features'] if isinstance(F,dict) else F
    for f in F:
        p=f['properties']
        if p['cleabs'] in vu or p['nature'] in('Sentier','Chemin','Piste cyclable','Escalier','Route empierrée') or f['geometry']['type']!='LineString': continue
        vu.add(p['cleabs']); c=np.array(f['geometry']['coordinates'],float); c=np.c_[c[:,0]-841700,c[:,2]-165,6516900-c[:,1]]; RS.append((c,p.get('sens_de_circulation') or '',p['cleabs'],p))
def vues(P,M,s0,h=2.9,pas=8,R=330):
    "caméra du jeu : haute, dans n'importe quelle file"
    o=[]
    for s in np.arange(max(5,s0-420),min(len(HS)-5,s0+420),pas):
        X,Z,tx,tz=[float(q[0]) for q in frame(G,np.array([s]))]
        for lt in(2.5,9.):
            e=np.array([X-tz*lt,HS[int(s)]+h,Z+tx*lt]); d=P-e; L=np.hypot(d[0],d[2]); av=d[0]*tx+d[2]*tz
            if L>R or av<-40 or av<L*.2 and av>0 and L>60 or L<3: continue
            if not rayon(*M,e[0],e[1],e[2],P[0],P[1]+1.4,P[2]): o.append((int(s),int(L))); break
    return o
def suites(p,d,Lmax=440):
    A=[]
    for c,s,i,_ in RS:
        if np.hypot(c[:,0]-p[0],c[:,2]-p[2]).min()>700: continue
        if s!='Sens inverse': A.append(c)
        if s!='Sens direct': A.append(c[::-1])
    K=lambda q:(round(q[0]),round(q[2])); D={}
    for i,c in enumerate(A): D.setdefault(K(c[0]),[]).append(i)
    best=(1e9,None,None)
    for i,c in enumerate(A):
        q,t=dens(c,1.)
        if len(q)<3: continue
        g=np.gradient(q[:,[0,2]],axis=0); g/=np.hypot(*g.T)[:,None]+1e-9; m=np.hypot(q[:,0]-p[0],q[:,2]-p[2])+12*(1-g@d)+.6*np.abs(q[:,1]-p[1]); j=m.argmin()
        if m[j]<best[0]: best=(m[j],i,q[j:])
    out=[]; pile=[(best[2],best[1],0,0.,frozenset([best[1]]))]
    while pile and len(out)<160:
        q,i,n,co,V=pile.pop(); L=len(q); c=A[i]; k=D.get(K(c[-1]),[]); t=(c[-1]-c[-2])[[0,2]]; t=t/np.hypot(*t); nx=[]
        for j in k:
            v=(A[j][1]-A[j][0])[[0,2]]; v=v/np.hypot(*v)
            if v@t>-.35 and j not in V: nx.append((v@t,j))
        if L>Lmax or not nx or n>14: out.append((q[:Lmax],co)); continue
        for a,j in sorted(nx)[::-1][:3]: pile.append((np.r_[q,dens(A[j],1.)[0]],j,n+1,co+(1-a),V|{j}))
    return best[0],out
if __name__=='__main__':
    BR={b['nom']:b for b in branches()}; R=pickle.load(open('prol91.pkl','rb')) if os.path.exists('prol91.pkl') else {}
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(26)):
        b=BR['X%d'%i]; P=np.array(b['P']).reshape(-1,3)[:,[0,2,1]]; s_,l_=sl(P[-1:,0],P[-1:,2]); k0=int(b['s0']//100); M=charge(max(0,k0-6),k0+14)
        e=P[-1]; v=vues(e,M,int(s_[0])); d=(P[-1]-P[-7])[[0,2]]; d/=np.hypot(*d); acc,V=suites(e,d)
        print('X%d'%i,'L',round(len(P)*4),'bout s',int(s_[0]),'l',int(l_[0]),'vu de',len(v),'min',min([z for _,z in v],default=None),'| accroche',round(acc,1),'var',len(V),flush=True)
        if acc>25 or not V: continue
        best=None
        for q,co in V:
            off=e-q[0]; k=np.clip(1-np.arange(len(q))/40.,0,1); k=(k*k*(3-2*k))[:,None]; q=q+off*k; r=np.c_[gf(q[:,0],4,mode='nearest'),q[:,1],gf(q[:,2],4,mode='nearest')]; r=np.r_[P[-12:],r[4:]]
            r=recale(r,M,ancre='début',bas=5.,haut=5.,rappel=.3)
            if r is None: continue
            Q,O,s,l,vv=bilan(r[0],M); mur=O[:,2]>0; hors=O[:,0]>1; marche=np.abs(np.r_[0,np.diff(Q[:,1])])>.5; bad=mur|marche|(np.abs(O[:,1])>.5)
            g=np.flatnonzero(np.convolve(bad,np.ones(4),'same')>=3); n=g[0]-3 if len(g) else len(Q)
            sc=min(n*2,420)-.25*hors[:n].sum()*2-4*bad[:n].sum()-25*co
            if best is None or sc>best[0]: best=(sc,Q[:n],n*2,int(hors[:n].sum()*2),int(bad[:n].sum()),co)
        if best is None: print('   rien'); continue
        sc,Q,n,h,bd,co=best; s,l=sl(Q[-1:,0],Q[-1:,2]); v=vues(Q[-1],M,int(s[0])); print('   → +%d m hors %d durs %d virages %.1f'%(n,h,bd,co),'bout s',int(s[0]),'l',int(l[0]),'vu de',len(v),'min',min([z for _,z in v],default=None),flush=True); R[i]=Q; pickle.dump(R,open('prol91.pkl','wb')); del M

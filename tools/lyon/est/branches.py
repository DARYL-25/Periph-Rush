# vraies trajectoires des voitures qui quittent ou rejoignent le périphérique (hors axe du jeu)
from bake import *; from flotte import *; import re
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as gf
import quai_def as Q3
J='/home/claude/periph-rush/js/'; SO=json.loads(re.search(r'LY_SORTIES = (\[.*?\]);?\n',open(J+'lyon-quai-data.js').read()+'\n').group(1))
tabl=np.load(D+'tables.npz')['hS']
def W(s,l): X,Z,tx,tz=frame(G,np.atleast_1d(np.array(s,float))); l=np.atleast_1d(l); return np.c_[X-tz*l,Z+tx*l]
# — filaire BD TOPO orienté —
SEG=[]
for d_ in('lyon','lyon2','lyon3'):
    for f in json.load(open(f'/home/claude/{d_}/routes.json')):
        p=f['properties']; c=np.array(f['geometry']['coordinates'],float)
        if p['nature'] in('Sentier','Chemin','Piste cyclable','Escalier','Route empierrée') : continue
        SEG.append((np.c_[c[:,0]-X0,Y0-c[:,1],c[:,2]-165],p.get('sens_de_circulation') or '',p['cleabs'],p['nature']))
u={}; [u.setdefault(a[2],a) for a in SEG]; SEG=list(u.values())
E=[]   # arcs orientés
for c,s,_,_ in SEG:
    if s!='Sens inverse': E.append(c)
    if s!='Sens direct': E.append(c[::-1])
K=lambda p:(round(p[0],0),round(p[1],0)); DEP={};ARR={}
for i,c in enumerate(E): DEP.setdefault(K(c[0]),[]).append(i); ARR.setdefault(K(c[-1]),[]).append(i)
def dens(c,p=2.): d=np.r_[0,np.cumsum(np.hypot(*np.diff(c[:,:2],axis=0).T))]; t=np.arange(0,d[-1],p); return np.c_[[np.interp(t,d,c[:,k]) for k in range(c.shape[1])]].T
def suit(p0,dir0,long,arr=False,libre=False):
    "suit le filaire depuis p0 dans la direction dir0 ; arr : remonte le courant"
    b=(1e9,None)
    for i,c in enumerate(E):
        if np.hypot(*(c[:,:2]-p0).T).min()>400: continue
        q=dens(c,1.); 
        if len(q)<3: continue
        t=np.gradient(q[:,:2],axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; m=np.hypot(*(q[:,:2]-p0).T)+12*(1-t@dir0); j=m.argmin()
        if m[j]<b[0]: b=(m[j],i,j,q)
    print('  accroche',round(b[0],1)); q=b[3]; o=[q[:b[2]+1][::-1]] if arr else [q[b[2]:]]; i=b[1]; n=len(o[0])
    KG=cKDTree(np.c_[G[1],G[2]]); best=[-1e9,None]
    def va(i,n,ch,pen,prof):
        if n>=long or prof>14:
            q=np.concatenate(ch)[:long]; v=min(KG.query(q[-1,:2])[0],220)+min(KG.query(q[len(q)*2//3,:2])[0],120)-pen
            if v>best[0]: best[:]=[v,q]
            return
        k=K(E[i][0]) if arr else K(E[i][-1]); L=(ARR if arr else DEP).get(k,[]); t=(E[i][0]-E[i][1])[:2] if arr else (E[i][-1]-E[i][-2])[:2]; t=t/np.hypot(*t); c=[]
        for j in L:
            v=(E[j][-2]-E[j][-1])[:2] if arr else (E[j][1]-E[j][0])[:2]; v=v/np.hypot(*v); a=v@t
            if a>-.35: c.append((a,j))
        if not c: va(i,long,ch,pen+(long-n)*1.2,99); return
        for a,j in sorted(c)[::-1][:3]:
            q=dens(E[j],1.); q=q[::-1] if arr else q; va(j,n+len(q),ch+[q],pen+25*(1-a),prof+1)
    if libre: va(i,n,o,0,0); return best[1]
    while n<long:
        k=K(E[i][0]) if arr else K(E[i][-1]); L=(ARR if arr else DEP).get(k,[]); t=(E[i][0]-E[i][1])[:2] if arr else (E[i][-1]-E[i][-2])[:2]; t=t/np.hypot(*t); best=(-.2,None)
        for j in L:
            v=(E[j][-2]-E[j][-1])[:2] if arr else (E[j][1]-E[j][0])[:2]; v=v/np.hypot(*v); a=v@t
            if a>best[0]: best=(a,j)
        if best[1] is None: break
        i=best[1]; q=dens(E[i],1.); q=q[::-1] if arr else q; o.append(q); n+=len(q)
    return np.concatenate(o)[:long]
SC=o3d.t.geometry.RaycastingScene()
for d_ in('lyon','lyon2','lyon3'):
    for f in glob.glob(f'/home/claude/{d_}/out/[sqb][0-9]*.bin'):
        if not re.match(r'[sqb]\d+\.bin',os.path.basename(f)): continue
        _,_,_,p,ix=lire(f)
        if len(ix): SC.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(ix.astype(np.uint32)))
def pose(q):
    "cote réelle du sol dessiné sous le tracé"
    y=q[:,2]; r=np.c_[q[:,0],y+2.2,q[:,1],np.tile([0,-1,0],(len(q),1))].astype(np.float32); t=SC.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); h=y+2.2-t; ok=np.isfinite(h)&(np.abs(h-y)<2.2); return h,ok
def joint(A,B,w=30):
    "A (x,z) connu puis B (x,z,y) du filaire : fondu progressif du décalage"
    j=np.hypot(*(B[:,:2]-A[-1]).T).argmin(); B=B[j:].copy(); off=A[-1]-B[0,:2]; k=np.clip(1-np.arange(len(B))/w,0,1); k=k*k*(3-2*k); B[:,:2]+=off*k[:,None]; return B[1:]

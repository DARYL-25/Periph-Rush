# prolonge js/lyon-data.js (0-10690) avec le nouveau tronçon
from quai_def import DOM as QD; from shapely.geometry import Point
from passe1 import *; import re, releve as RV
P='/home/claude/periph-rush/js/lyon-data.js'; O='/home/claude/lyon6/lyon-data-v77.js'
if not os.path.exists(O): import shutil; shutil.copy(P,O)
J={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',open(O).read())}
F=21000; R=lambda a,n=2:[round(float(q),n)+0.0 for q in a]
k0=8960; ax=np.arange(k0*2,F+31,2.); X=G[1][ax.astype(int)];Z=G[2][ax.astype(int)]; xz=J['LY_AXE'][:k0*2]
for a,b in zip(X,Z): xz+= [round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=3570; kk=k[n0:]
def lig(l): X,Z,tx,tz=frame(G,kk.astype(float)); return sol(X-tz*l,Z+tx*l)
SR=T['SR'][kk];NO=T['NO'][kk]; gr=np.median([lig(SR+q) for q in(3.2,4.2,5.2)],0); gl=np.median([lig(NO-q) for q in(3,4)],0)
bl=np.full(len(kk),.62); q_=kk.astype(float); m_=(q_>=RV.BL[0][0])&(q_<=RV.BL[-1][0]); bl[m_]=RV.I(RV.BL,q_[m_]); C=J['LY_TAB']
new=dict(hS=T['hS'][kk],hN=T['hN'][kk],NI=T['NI'][kk],NO=NO,SR=SR,gR=gr,gL=gl,BL=bl,BR=T['BR'][kk]); tb={q:C[q][:n0]+R(v) for q,v in new.items()}
for q in tb: print(q,'raccord',round(abs(C[q][n0]-new[q][0]),3))
B_=[]
def _libre(a):
    "pas d'arbre sur une chaussée ni entre un mur et la voie"
    import quai_def as Q_, murs_soie as MS_; from shapely.geometry import Point
    from passe1 import sl as _sl
    if not 17950<a[0]<21000: return True
    s_,l_=_sl(np.array([float(a[1])]),np.array([float(a[3])])); s_,l_=float(s_[0]),float(l_[0]); w=float(MS_.pied(MS_.WR,s_))
    import ponts_def as PD_, cusset as CU_; global _PT
    if '_PT' not in globals(): _PT=[PD_.polyg(PD_.nv(k)) for k in PD_.NV]+[PD_.polyg([PD_._sl(CU_.GA+CU_.JO[1:]+CU_.GB[1:]),PD_._sl(CU_.DR)])]
    if any(q.distance(Point(a[1],a[3]))<a[5]*.75+.4 for q in _PT): return False
    return not(Q_.DOM.buffer(.6).contains(Point(s_,l_)) or (w==w and 8<l_<w+1.6 and not(19275<s_<19400 and l_<24)))
for a_ in filter(_libre,json.load(open(D+'arbres_pilote.json'))):
    s_=a_[0]; l_=float(sl(np.array([a_[1]]),np.array([a_[3]]))[1][0]); dm=s_<17900
    if 0<l_<T['BR'][min(int(s_),20999)]+1 or T['NO'][min(int(s_),20999)]-2<l_<=0: dm=True
    if 17930<s_<18175 and abs(l_)<24: dm=True
    if QD.contains(Point(s_,l_)): dm=True
    r_=int(s_*7+l_*3)%10
    if a_[4]>9 and s_>19480 and l_>14 and r_<5: a_[6]=4   # peupliers de la Rize
    if not dm: B_.append(a_)
A=B_+json.load(open(D+'arbustes.json')); A.sort(); o=[]
w=7; T0=J['LY_ARBRES']; [o.extend(T0[i:i+w]) for i in range(0,len(T0),w) if T0[i]<17900]; [o.extend(q) for q in A]
RT=[json.load(open(D+f'rt/{c}.json')) for c in range(179,210)]; rt=[J['LY_RT'][0][:179]+[q[0] for q in RT],J['LY_RT'][1][:179]+[q[1] for q in RT]]
open(P,'w').write('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {json.dumps(xz,separators=(",",":"))};',f'export const LY_TAB = {json.dumps(tb,separators=(",",":"))};',f'export const LY_ARBRES = {json.dumps(o,separators=(",",":"))};',f'export const LY_RT = {json.dumps(rt)};'])+'\n')
import re as _r; _t=open(P).read(); open(P,'w').write(_r.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',_t))
print(os.path.getsize(P),len(A),{q:len(v) for q,v in tb.items()},len(xz)/2)

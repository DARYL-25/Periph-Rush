# prolonge js/lyon-data.js (0-10690) avec le nouveau tronçon
from quai_def import DOM as QD; from shapely.geometry import Point
from passe1 import *; import re, releve as RV
P='/home/claude/periph-rush/js/lyon-data.js'; O='/home/claude/lyon5/lyon-data-v74.js'
if not os.path.exists(O): import shutil; shutil.copy(P,O)
J={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',open(O).read())}
F=17900; R=lambda a,n=2:[round(float(q),n)+0.0 for q in a]
k0=7030; ax=np.arange(k0*2,F+31,2.); X=G[1][ax.astype(int)];Z=G[2][ax.astype(int)]; xz=J['LY_AXE'][:k0*2]
for a,b in zip(X,Z): xz+= [round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=2816; kk=k[n0:]
def lig(l): X,Z,tx,tz=frame(G,kk.astype(float)); return sol(X-tz*l,Z+tx*l)
SR=T['SR'][kk];NO=T['NO'][kk]; gr=np.median([lig(SR+q) for q in(3.2,4.2,5.2)],0); gl=np.median([lig(NO-q) for q in(3,4)],0)
bl=np.full(len(kk),.62); q_=kk.astype(float); m_=(q_>=RV.BL[0][0])&(q_<=RV.BL[-1][0]); bl[m_]=RV.I(RV.BL,q_[m_]); C=J['LY_TAB']
new=dict(hS=T['hS'][kk],hN=T['hN'][kk],NI=T['NI'][kk],NO=NO,SR=SR,gR=gr,gL=gl,BL=bl,BR=T['BR'][kk]); tb={q:C[q][:n0]+R(v) for q,v in new.items()}
for q in tb: print(q,'raccord',round(abs(C[q][n0]-new[q][0]),3))
B_=[]
for a_ in json.load(open(D+'arbres_pilote.json')):
    s_=a_[0]; l_=float(sl(np.array([a_[1]]),np.array([a_[3]]))[1][0]); dm=s_<14100
    if 14288<s_<14312 and abs(l_)<30: dm=True
    if 0<l_<T['BR'][min(int(s_),17899)]+1 or -31<l_<=0 and 14560<s_: dm=True
    if QD.contains(Point(s_,l_)): dm=True
    if a_[4]<6 and 14974<s_<15262 and 16<l_<24: dm=True
    r_=int(s_*7+l_*3)%10
    if a_[4]>8 and ((s_<14520 and r_<(6 if l_>0 else 2)) or 16600<s_<16900 and 22<l_<40 or 14100<s_<14330): a_[6]=2     # cèdres et pins de Parilly, sapins de l'ancien hôpital
    if a_[4]>13 and 16500<s_<16620 and l_>22: a_[6]=4
    if not dm: B_.append(a_)
A=B_+json.load(open(D+'arbustes.json')); A.sort(); o=[]
w=7; T0=J['LY_ARBRES']; [o.extend(T0[i:i+w]) for i in range(0,len(T0),w) if T0[i]<14100]; [o.extend(q) for q in A]
RT=[json.load(open(D+f'rt/{c}.json')) for c in range(141,179)]; rt=[J['LY_RT'][0][:141]+[q[0] for q in RT],J['LY_RT'][1][:141]+[q[1] for q in RT]]
open(P,'w').write('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {json.dumps(xz,separators=(",",":"))};',f'export const LY_TAB = {json.dumps(tb,separators=(",",":"))};',f'export const LY_ARBRES = {json.dumps(o,separators=(",",":"))};',f'export const LY_RT = {json.dumps(rt)};'])+'\n')
import re as _r; _t=open(P).read(); open(P,'w').write(_r.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',_t))
print(os.path.getsize(P),len(A),{q:len(v) for q,v in tb.items()},len(xz)/2)

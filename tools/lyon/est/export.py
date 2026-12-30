# prolonge js/lyon-data.js (0-3300) avec le nouveau tronçon
from passe1 import *; import re
P='/home/claude/periph-rush/js/lyon-data.js'; O='/home/claude/lyon3/lyon-data-v70.js'
if not os.path.exists(O): import shutil; shutil.copy(P,O)
J={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',open(O).read())}
F=10800; R=lambda a,n=2:[round(float(q),n)+0.0 for q in a]
k0=3345; ax=np.arange(k0*2,F+1,2.); X=G[1][ax.astype(int)];Z=G[2][ax.astype(int)]; xz=J['LY_AXE'][:k0*2]
for a,b in zip(X,Z): xz+= [round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=1338; kk=k[n0:]
def lig(l): X,Z,tx,tz=frame(G,kk.astype(float)); return sol(X-tz*l,Z+tx*l)
SR=T['SR'][kk];NO=T['NO'][kk]; gr=np.median([lig(SR+q) for q in(3.2,4.2,5.2)],0); gl=np.median([lig(NO-q) for q in(3,4)],0)
tb={q:J['LY_TAB'][q][:n0]+R(T[q][kk]) for q in('hS','hN','NI','NO','SR')}; tb['gR']=J['LY_TAB']['gR'][:n0]+R(gr); tb['gL']=J['LY_TAB']['gL'][:n0]+R(gl)
A=json.load(open(D+'arbres_pilote.json'))
import releve as RV
bl=np.where(kk<6700,.62,0.)+0; q_=kk.astype(float); bl=np.full(len(kk),.62)
for P_ in(RV.BL,RV.BL2,RV.BL3): m_=(q_>=P_[0][0])&(q_<=P_[-1][0]); bl[m_]=RV.I(P_,q_[m_])
bl[(q_>=7345)&(q_<7885)]=.62; bl=np.maximum(bl,-24); bl[q_>=9990]=.62
old=[.62]*n0; tb['BL']=old+R(bl); srv=[v+2.1 for v in J['LY_TAB']['SR'][:n0]]; tb['BR']=R(srv)+R(T['BR'][kk])
B_=[]
for a_ in A:
    s_=a_[0]; l_=float(sl(np.array([a_[1]]),np.array([a_[3]]))[1][0])
    if 7878<s_<8045 and l_>17: a_[6]=6; a_[5]=max(a_[5],1.6)
    if 7270<s_<7470 and 18<l_<50: a_[6]=2
    if 7120<s_<7200 and l_<-60: continue
    dm=False
    if (7494<s_<7560 and -12<l_<12) or (7190<s_<7262 and abs(l_)<20): dm=True
    if 7625<s_<7700 and -12<l_<13: dm=True
    if a_[4]<8 and 8930<s_<9320 and 15<l_<100: dm=True   # portiques d'usine pris pour des arbres
    if 10480<s_<10545 and a_[4]<9: dm=True
    if not dm: B_.append(a_)
A=B_+json.load(open(D+'arbustes.json'))
A.sort(); o=J['LY_ARBRES'][:]; [o.extend(q) for q in A]
RT=[json.load(open(D+f'rt/{c}.json')) for c in range(67,108)]; rt=[J['LY_RT'][0]+[q[0] for q in RT],J['LY_RT'][1]+[q[1] for q in RT]]
open(P,'w').write('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {json.dumps(xz,separators=(",",":"))};',f'export const LY_TAB = {json.dumps(tb,separators=(",",":"))};',f'export const LY_ARBRES = {json.dumps(o,separators=(",",":"))};',f'export const LY_RT = {json.dumps(rt)};'])+'\n')
import re as _r; _t=open(P).read(); open(P,'w').write(_r.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',_t))
print(os.path.getsize(P),len(A),{q:len(v) for q,v in tb.items()},len(xz)/2)

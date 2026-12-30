# prolonge js/lyon-data.js (0-3300) avec le nouveau tronçon
from passe1 import *; import re
P='/home/claude/periph-rush/js/lyon-data.js'; O='/home/claude/lyon2/lyon-data-v69.js'
if not os.path.exists(O): import shutil; shutil.copy(P,O)
J={m[0]:json.loads(m[1]) for m in re.findall(r'export const (\w+) = (.*?);\n',open(O).read())}
F=6700; R=lambda a,n=2:[round(float(q),n)+0.0 for q in a]
k0=1626; ax=np.arange(k0*2,F+1,2.); X=G[1][ax.astype(int)];Z=G[2][ax.astype(int)]; xz=J['LY_AXE'][:k0*2]
for a,b in zip(X,Z): xz+= [round(float(a),2),round(float(b),2)]
k=np.arange(0,F+1,5); n0=644; kk=k[n0:]
def lig(l): X,Z,tx,tz=frame(G,kk.astype(float)); return sol(X-tz*l,Z+tx*l)
SR=T['SR'][kk];NO=T['NO'][kk]; gr=np.median([lig(SR+q) for q in(3.2,4.2,5.2)],0); gl=np.median([lig(NO-q) for q in(3,4)],0)
tb={q:J['LY_TAB'][q][:n0]+R(T[q][kk]) for q in('hS','hN','NI','NO','SR')}; tb['gR']=J['LY_TAB']['gR'][:n0]+R(gr); tb['gL']=J['LY_TAB']['gL'][:n0]+R(gl)
A=json.load(open(D+'arbres_pilote.json'))
CY=[(5342,20.4),(5341,22.6),(5374,20.6),(5373,22.6),(5401,20.6),(5398,22.8),(5434,20.4),(5432,21.6),(5214,-23),(5216,-25),(5246,-23.5),(5248,-25.4),(5283,-23),(5285,-25),(5311,-23.2),(5313,-25),(5548,21),(5552,22.6)]
for q,l in CY: X_,Z_,tx_,tz_=[v[0] for v in frame(G,np.array([float(q)]))]; x_,z_=X_-tz_*l,Z_+tx_*l; A.append([float(q),round(x_,1),round(float(sol(np.array([x_]),np.array([z_]))[0]),1),round(z_,1),8.6+(q%3)*.7,1.0,6])
A.sort(); o=J['LY_ARBRES'][:]; [o.extend(q) for q in A]
RT=[json.load(open(D+f'rt/{c}.json')) for c in range(33,67)]; rt=[J['LY_RT'][0]+[q[0] for q in RT],J['LY_RT'][1]+[q[1] for q in RT]]
open(P,'w').write('\n'.join(['// généré par tools/lyon/export.py — axe, profils et arbres réels (LiDAR + orthophoto + photomaillage Métropole de Lyon 2023, BD TOPO IGN)',f'export const LY_AXE = {json.dumps(xz,separators=(",",":"))};',f'export const LY_TAB = {json.dumps(tb,separators=(",",":"))};',f'export const LY_ARBRES = {json.dumps(o,separators=(",",":"))};',f'export const LY_RT = {json.dumps(rt)};'])+'\n')
import re as _r; _t=open(P).read(); open(P,'w').write(_r.sub(r'(?<![\d.])-0(\.0+)?(?=[,\]])','0',_t))
print(os.path.getsize(P),len(A),{q:len(v) for q,v in tb.items()},len(xz)/2)
